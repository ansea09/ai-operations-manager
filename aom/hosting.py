"""Bounded anonymous HTTP ingress for a selected public source profile.

The process-wide limits are local to one ASGI event loop/process. They protect
resource use without recording client IPs. They are not fair per-user quotas,
DDoS protection or a hard CPU execution deadline.
"""
from dataclasses import dataclass
import logging
import math
import re
import time
from urllib.parse import urlsplit

from .common import AOMError

BODY_LIMIT = 65536
URI_LIMIT = 8192
HEADER_LIMIT = 16384
MAX_PUBLIC_ORIGINS = 8
CATALOG = '/.well-known/ai-catalog.json'
SERVER_CARD_PATH = '/mcp/server-card'
WELL_KNOWN_SERVER_CARD_PATH = '/.well-known/mcp/server-card.json'
PUBLIC_DISCOVERY_PATHS = frozenset({CATALOG, SERVER_CARD_PATH, WELL_KNOWN_SERVER_CARD_PATH})
STATIC_ASSET_PATHS = frozenset({
    '/assets/library.css',
    '/assets/connect.js',
    '/assets/mark.svg',
    '/assets/mark-light.svg',
    '/assets/mark-dark.svg',
    '/assets/favicon-light-32.png',
    '/assets/favicon-dark-32.png',
    '/assets/apple-touch-icon.png',
    '/assets/icon-512-light.png',
    '/assets/icon-512-dark.png',
    '/assets/handbook-mcp-light.webp',
    '/assets/handbook-mcp-dark.webp',
    '/assets/og-card.png',
    '/favicon.ico',
    '/favicon.png',
    '/apple-touch-icon.png',
    '/robots.txt',
})


def _validate_origin(origin):
    parsed = urlsplit(origin)
    host = parsed.hostname
    port = parsed.port
    if (parsed.scheme != 'https' or not host or parsed.username is not None
            or parsed.password is not None or parsed.path or parsed.query or parsed.fragment
            or not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', host)
            or any(not part or len(part) > 63 or part.startswith('-') or part.endswith('-') for part in host.split('.'))
            or len(host) > 253 or '*' in origin
            or origin != 'https://' + host + (':' + str(port) if port is not None else '')
            or (port is not None and not 1 <= port <= 65535)):
        raise ValueError()


def _authorities(origin):
    parsed = urlsplit(origin)
    if parsed.port in {None, 443}:
        return (parsed.hostname, parsed.hostname + ':443')
    return (parsed.hostname + ':' + str(parsed.port),)


@dataclass(frozen=True)
class PublicHosting:
    origin: str
    rate_per_second: float = 20.0
    burst: int = 60
    max_concurrent: int = 24
    receive_timeout: float = 10.0
    additional_origins: tuple[str, ...] = ()
    health_rate_per_second: float = 1.0
    health_burst: int = 2
    max_pattern_searches: int = 16
    asset_rate_per_second: float = 60.0
    asset_burst: int = 120
    max_asset_concurrent: int = 16

    def __post_init__(self):
        try:
            _validate_origin(self.origin)
            if not isinstance(self.additional_origins, (tuple, list)):
                raise ValueError()
            for origin in self.additional_origins:
                _validate_origin(origin)
            origins = tuple(dict.fromkeys((self.origin, *self.additional_origins)))
            if len(origins) > MAX_PUBLIC_ORIGINS:
                raise ValueError()
            object.__setattr__(self, 'additional_origins', origins[1:])
            for value in (self.rate_per_second, self.health_rate_per_second, self.asset_rate_per_second, self.receive_timeout):
                if type(value) not in {int, float} or not math.isfinite(value) or value <= 0:
                    raise ValueError()
            for value in (self.burst, self.health_burst, self.asset_burst):
                if type(value) is not int or not 1 <= value <= 10000:
                    raise ValueError()
            for value in (self.max_concurrent, self.max_pattern_searches, self.max_asset_concurrent):
                if type(value) is not int or not 1 <= value <= 128:
                    raise ValueError()
        except (ValueError, TypeError, AttributeError):
            raise AOMError('invalid_argument', 'Public hosting requires at most eight exact HTTPS origins and positive bounded limits.') from None

    @property
    def origins(self):
        return (self.origin, *self.additional_origins)

    @property
    def hostname(self):
        return urlsplit(self.origin).hostname

    @property
    def hostnames(self):
        return tuple(dict.fromkeys(urlsplit(origin).hostname for origin in self.origins))

    @property
    def authorities(self):
        return tuple(dict.fromkeys(authority for origin in self.origins for authority in _authorities(origin)))

    def origin_for_authority(self, authority):
        """Return only a configured origin; forwarded authority is never consulted."""
        for origin in self.origins:
            if authority.lower() in _authorities(origin):
                return origin
        raise AOMError('invalid_argument', 'Host is not allowed.')


class TokenBucket:
    """Single-event-loop bucket; no client identity or request content is stored."""
    def __init__(self, rate, burst, clock=time.monotonic):
        self.rate = rate
        self.capacity = burst
        self.tokens = float(burst)
        self.clock = clock
        self.last = clock()

    def take(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + max(0, now - self.last) * self.rate)
        self.last = max(self.last, now)
        if self.tokens < 1:
            return False
        self.tokens -= 1
        return True


@dataclass
class _RequestQuota:
    bucket: TokenBucket
    max_concurrent: int
    active: int = 0


class PublicBoundary:
    def __init__(self, inner, settings):
        self.inner = inner
        self.settings = settings
        self.readers = _RequestQuota(TokenBucket(settings.rate_per_second, settings.burst), settings.max_concurrent)
        self.readiness = _RequestQuota(TokenBucket(settings.health_rate_per_second, settings.health_burst), 1)
        self.assets = _RequestQuota(TokenBucket(settings.asset_rate_per_second, settings.asset_burst), settings.max_asset_concurrent)

    @property
    def active(self):
        return self.readers.active + self.readiness.active + self.assets.active

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            await self.inner(scope, receive, send)
            return
        from starlette.responses import PlainTextResponse
        import anyio

        async def reject(message, status, retry=False):
            headers = {'Cache-Control': 'no-store'}
            if retry:
                headers['Retry-After'] = '1'
            await PlainTextResponse(message, status_code=status, headers=headers)(scope, receive, send)

        headers = scope.get('headers', [])
        if sum(len(k) + len(v) + 4 for k, v in headers) > HEADER_LIMIT:
            await reject('Request headers exceed the public limit.', 431)
            return
        if len(scope.get('raw_path', scope.get('path', '').encode())) + len(scope.get('query_string', b'')) > URI_LIMIT:
            await reject('Request URI exceeds the public limit.', 414)
            return
        host_values = [v for k, v in headers if k.lower() == b'host']
        origins = [v for k, v in headers if k.lower() == b'origin']
        lengths = [v for k, v in headers if k.lower() == b'content-length']
        try:
            if len(host_values) != 1 or host_values[0].decode('ascii').lower() not in self.settings.authorities:
                await reject('Host is not allowed.', 400)
                return
            is_discovery_cors = (
                scope['path'] in PUBLIC_DISCOVERY_PATHS
                and scope['method'] in ('GET', 'HEAD', 'OPTIONS')
            )
            if len(origins) > 1 or (origins and not is_discovery_cors and origins[0].decode('ascii') not in self.settings.origins):
                await reject('Origin is not allowed.', 403)
                return
            if origins and is_discovery_cors:
                origins[0].decode('ascii')
            if len(lengths) > 1 or (lengths and not re.fullmatch(rb'[0-9]{1,10}', lengths[0])):
                await reject('Invalid request length.', 400)
                return
        except UnicodeError:
            await reject('Invalid request headers.', 400)
            return
        if lengths and int(lengths[0]) > BODY_LIMIT:
            await reject('Request exceeds the public limit.', 413)
            return
        is_health = scope['path'] == '/healthz' and scope['method'] in ('GET', 'HEAD')
        is_asset = scope['path'] in STATIC_ASSET_PATHS and scope['method'] in ('GET', 'HEAD')
        quota = self.readiness if is_health else self.assets if is_asset else self.readers
        if quota.active >= quota.max_concurrent:
            await reject('The public service is busy. Retry later.', 503, True)
            return
        if not quota.bucket.take():
            await reject('The public request rate is exceeded. Retry later.', 429, True)
            return
        quota.active += 1
        started = False
        async def bounded_send(message):
            nonlocal started
            if message['type'] == 'http.response.start':
                started = True
            await send(message)
        try:
            parts = []
            size = 0
            try:
                with anyio.fail_after(self.settings.receive_timeout):
                    while True:
                        message = await receive()
                        if message['type'] != 'http.request':
                            return
                        raw = message.get('body', b'')
                        size += len(raw)
                        if size > BODY_LIMIT:
                            await reject('Request exceeds the public limit.', 413)
                            return
                        parts.append(raw)
                        if not message.get('more_body', False):
                            break
            except TimeoutError:
                await reject('Request body was not received in time.', 408)
                return
            body = b''.join(parts)
            first = True
            async def replay():
                nonlocal first
                if first:
                    first = False
                    return {'type': 'http.request', 'body': body, 'more_body': False}
                return await receive()
            await self.inner(scope, replay, bounded_send)
        except Exception:
            # Do not let request-derived exception details reach a server logger.
            logging.getLogger('aom.hosting').warning('Public request failed.')
            if not started:
                await reject('The public service could not complete the request.', 503)
        finally:
            quota.active -= 1
