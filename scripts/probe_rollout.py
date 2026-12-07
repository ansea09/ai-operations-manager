#!/usr/bin/env python3
"""Sample a public MCP rollout. Write one bounded JSON record per operation to stdout."""
import argparse
import asyncio
import copy
from contextvars import ContextVar
from datetime import datetime, timezone
import hashlib
import ipaddress
import json
import logging
import math
import os
from pathlib import Path
import re
import ssl
import time
from urllib.parse import urlsplit

import anyio
import certifi
import httpx2
from mcp import ClientSession, MCPError
from mcp.client.streamable_http import streamable_http_client
from mcp.types import REQUEST_TIMEOUT

GUIDE = 'OM.G05'
HASH = re.compile(r'[a-f0-9]{64}')
TOOLS = ('get_corpus_status', 'search', 'read_section')
RPC_METHODS = ('initialize', 'notifications/initialized', 'tools/list', 'prompts/list', 'tools/call')
TLS_MESSAGES = {1: 'client_hello', 2: 'server_hello', 4: 'new_session_ticket',
                8: 'encrypted_extensions', 11: 'certificate', 13: 'certificate_request',
                15: 'certificate_verify', 20: 'finished', 24: 'key_update'}
RECORDS = ContextVar('probe_records', default=None)


def extra(stream, name):
    """Optional transport metadata must never change the measured outcome."""
    try:
        return stream.get_extra_info(name)
    except Exception:
        return None


def connection_details(row, stream):
    address = extra(stream, 'server_addr')
    try:
        ip = ipaddress.ip_address(address[0])
        port = address[1]
        if '%' not in str(ip) and type(port) is int and 0 < port <= 65535:
            row['peer'] = {'ip': str(ip), 'port': port, 'ip_version': ip.version}
    except Exception:
        pass
    obj = extra(stream, 'ssl_object')
    if obj is None:
        return
    tls = row.setdefault('tls', {})
    try:
        version, cipher, alpn = obj.version(), obj.cipher(), obj.selected_alpn_protocol()
        if version in ('TLSv1', 'TLSv1.1', 'TLSv1.2', 'TLSv1.3'):
            tls['version'] = version
        if cipher and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', cipher[0]):
            tls['cipher'] = cipher[0]
            tls['cipher_bits'] = cipher[2]
        if alpn in (None, 'http/1.1', 'h2'):
            tls['alpn'] = alpn
        tls['session_reused'] = bool(obj.session_reused)
        certificate = obj.getpeercert(binary_form=True)
        if isinstance(certificate, bytes) and 0 < len(certificate) <= 1048576:
            tls['certificate_sha256'] = hashlib.sha256(certificate).hexdigest()
    except Exception:
        tls['negotiation_metadata_unavailable'] = True


class ProbeTrace:
    """Bounded transport metadata; never retain payloads, keys or exception text."""

    def __init__(self):
        self.requests = []
        self.active_tls = None
        self.tls_trace_available = False

    def ssl_context(self):
        # Retain the probe's CA selection. A native truststore wrapper on
        # macOS can accept _msg_callback without delivering handshake events.
        if cafile := os.environ.get('SSL_CERT_FILE'):
            context = ssl.create_default_context(cafile=cafile)
        elif capath := os.environ.get('SSL_CERT_DIR'):
            context = ssl.create_default_context(capath=capath)
        else:
            context = ssl.create_default_context(cafile=certifi.where())
        if hasattr(context, '_msg_callback'):
            try:
                context._msg_callback = self.tls_message
                self.tls_trace_available = True
            except (AttributeError, NotImplementedError):
                pass
        return context

    def tls_message(self, connection, direction, version, content_type, message_type, _data):
        # CPython's optional debug callback exposes decrypted handshake bytes.
        # Deliberately ignore those bytes: only bounded protocol event labels
        # and monotonic timings may leave this callback. It never raises.
        try:
            state = self.active_tls
            if state is None or direction not in ('read', 'write') or int(content_type) not in (21, 22):
                return
            tls = state['row']['tls']
            messages = tls['messages']
            if len(messages) >= 32:
                tls['messages_truncated'] = True
                return
            kind = int(message_type)
            messages.append({'direction': direction, 'content_type': int(content_type),
                'message_type': kind, 'message': TLS_MESSAGES.get(kind, 'other')
                if int(content_type) == 22 else 'alert',
                'elapsed_ms': round((time.monotonic() - state['phase_start']) * 1000)})
        except Exception:
            return

    def mark(self):
        return len(self.requests)

    async def request(self, request):
        # Requests originate in this probe. Still allowlist labels rather than
        # copying arbitrary RPC names or arguments into an operational log.
        try:
            value = json.loads(request.content)
            if not isinstance(value, dict):
                value = {}
        except (ValueError, httpx2.RequestNotRead):
            value = {}
        method = value.get('method')
        row = {'rpc_method': method if method in RPC_METHODS else 'other',
               'phase': 'waiting_for_transport', 'phases_ms': {}}
        if method == 'tools/call':
            params = value.get('params')
            name = params.get('name') if isinstance(params, dict) else None
            row['tool'] = name if name in TOOLS else 'other'
        began = time.monotonic()
        state = {'row': row, 'began': began, 'began_wall': time.time(),
                 'phase_start': began, 'finished': None, 'finished_wall': None}
        row['started_utc'] = datetime.now(timezone.utc).isoformat(timespec='milliseconds')
        if len(self.requests) < 24:  # Two bounded attempts need at most 11 requests.
            self.requests.append(state)
        request.extensions['aom_probe'] = state
        pending_tls = None

        async def trace(event, info):
            nonlocal pending_tls
            component, _, action = event.rpartition('.')
            name = component.rsplit('.', 1)[-1]
            if name not in {'connect_tcp', 'start_tls', 'send_request_headers',
                            'send_request_body', 'receive_response_headers', 'receive_response_body'}:
                return
            now = time.monotonic()
            if action == 'started':
                row['phase'] = name
                state['phase_start'] = now
                if name == 'start_tls':
                    row['tls'] = {'message_trace_available': self.tls_trace_available,
                                  'openssl': ssl.OPENSSL_VERSION, 'messages': []}
                    context = info.get('ssl_context')
                    if isinstance(context, ssl.SSLContext):
                        row['tls'].update(verify_mode=int(context.verify_mode),
                                          check_hostname=context.check_hostname)
                    hostname = info.get('server_hostname')
                    if isinstance(hostname, str) and hostname == request.url.host:
                        row['tls']['server_name'] = hostname
                    self.active_tls = state
            elif action in {'complete', 'failed'}:
                row['phases_ms'][name] = round((now - state['phase_start']) * 1000)
                if action == 'complete' and name in ('connect_tcp', 'start_tls'):
                    # Save the socket peer BEFORE TLS: failures must still have
                    # the actual connected IP, not a later DNS lookup result.
                    connection_details(row, info.get('return_value'))
                    if name == 'connect_tcp' and request.url.scheme == 'https':
                        pending_tls = info.get('return_value')
                if name == 'start_tls':
                    self.active_tls = None
                    stream, pending_tls = pending_tls, None
                    # During the handshake the pool does not yet own the
                    # stream. httpcore2 handles ordinary TLS errors, but
                    # cancellation by the MCP session bypasses that cleanup.
                    if (action == 'failed' and stream is not None
                            and isinstance(info.get('exception'), asyncio.CancelledError)):
                        with anyio.CancelScope(shield=True):
                            await stream.aclose()
                if action == 'failed':
                    row['phase'] = name
                    row['transport_outcome'] = 'interrupted'
                    state['finished'] = now
                    state['finished_wall'] = time.time()
                    kind = type(info.get('exception')).__name__
                    row['transport_error_type'] = kind if kind in (
                        'ConnectTimeout', 'ConnectError', 'SSLError', 'SSLCertVerificationError',
                        'CancelledError', 'TimeoutError') else 'other'
                elif name == 'receive_response_body':
                    row['phase'] = 'complete'
                    state['finished'] = now
                    state['finished_wall'] = time.time()
        request.extensions['trace'] = trace

    async def response(self, response):
        state = response.request.extensions['aom_probe']
        row = state['row']
        row['http_status'] = response.status_code
        row['headers_ms'] = round((time.monotonic() - state['began']) * 1000)
        # A reused connection has no connect/start_tls events on this request.
        connection_details(row, response.extensions.get('network_stream'))
        if response.status_code == 202 and row['rpc_method'] == 'notifications/initialized':
            # The MCP SDK returns on 202 without consuming the HTTP stream.
            # Even an empty body must reach EOF to make HTTP/1.1 reusable.
            # Otherwise every first tool call pays for another TCP/TLS handshake.
            size = 0
            async for chunk in response.aiter_bytes():
                size += len(chunk)
                if size > 65536:
                    raise httpx2.RemoteProtocolError('Notification response exceeds the probe limit.')
            row['phase'] = 'complete'
            state['finished'] = time.monotonic()
            state['finished_wall'] = time.time()

    def since(self, mark):
        now = time.monotonic()
        result = []
        for state in self.requests[mark:]:
            row = copy.deepcopy(state['row'])
            end = state['finished'] if state['finished'] is not None else now
            row['elapsed_ms'] = round((end - state['began']) * 1000)
            wall_end = state['finished_wall'] if state['finished_wall'] is not None else time.time()
            row['elapsed_wall_ms'] = round((wall_end - state['began_wall']) * 1000)
            # A difference can mean suspension OR clock adjustment, not a
            # server delay. Keep both clocks instead of assigning a cause.
            row['wall_minus_monotonic_ms'] = row['elapsed_wall_ms'] - row['elapsed_ms']
            if state['finished'] is None:
                row['phase_elapsed_ms'] = round((now - state['phase_start']) * 1000)
            result.append(row)
        return {'http_requests': result}


def endpoint(value):
    parsed = urlsplit(value)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment
            or parsed.path not in ('', '/', '/mcp', '/mcp/')):
        raise argparse.ArgumentTypeError('Use an anonymous HTTPS origin or its /mcp endpoint.')
    return f'https://{parsed.netloc}/mcp'


def emit(context, tool, outcome, elapsed=0.0, **fields):
    record = {**context, 'time_utc': datetime.now(timezone.utc).isoformat(timespec='milliseconds'),
              'operation': tool, 'outcome': outcome, 'elapsed_ms': round(elapsed * 1000), **fields}
    print(json.dumps(record, separators=(',', ':')), flush=True)
    if RECORDS.get() is not None:
        RECORDS.get().append(record)


def transient_failure(exc):
    """Retry only the read-only probe's transport failures, never arbitrary MCP tools."""
    if isinstance(exc, BaseExceptionGroup):
        return bool(exc.exceptions) and all(transient_failure(e) for e in exc.exceptions)
    chain, seen = exc, set()
    while chain is not None and id(chain) not in seen:
        seen.add(id(chain))
        if isinstance(chain, ssl.SSLCertVerificationError):
            return False
        chain = chain.__cause__ or chain.__context__
    return (isinstance(exc, (httpx2.ConnectTimeout, httpx2.ReadTimeout, httpx2.WriteTimeout,
                            httpx2.ConnectError, httpx2.ReadError, httpx2.WriteError))
            or isinstance(exc, MCPError) and exc.code == REQUEST_TIMEOUT)


def failure(exc):
    if isinstance(exc, BaseExceptionGroup):
        return failure(exc.exceptions[0])
    for cls, kind in ((httpx2.ConnectTimeout, 'connect'), (httpx2.ReadTimeout, 'read'),
                      (httpx2.WriteTimeout, 'write'), (httpx2.PoolTimeout, 'pool'),
                      (TimeoutError, 'operation')):
        if isinstance(exc, cls):
            return {'reason': 'timeout', 'timeout_kind': kind}
    if isinstance(exc, MCPError) and exc.code == REQUEST_TIMEOUT:
        return {'reason': 'timeout', 'timeout_kind': 'mcp_response'}
    if isinstance(exc, httpx2.HTTPStatusError):
        return {'reason': 'http_error', 'http_status': exc.response.status_code}
    return {'reason': 'transport_error'}


def validated_fields(tool, data):
    if tool == 'get_corpus_status':
        units = data['completeness']['available_units']
        if type(units) is int and units > 0:
            return {'available_units': units}
    elif tool == 'search':
        rows = data['results']
        if isinstance(rows, list) and len(rows) == 1 and rows[0]['id'] == GUIDE:
            return {'matches': len(rows)}
    else:
        text = data['text']
        raw = text.encode('utf-8')
        digest = hashlib.sha256(raw).hexdigest()
        if (data['id'] == GUIDE and raw and data['complete'] is True and data['offset'] == 0
                and data['next_offset'] is None and data['total_characters'] == len(text)
                and data['content_sha256'] == digest):
            return {'bytes': len(raw), 'sha256': digest}
    raise ValueError('Invalid result')


async def setup_operation(client, context, name, trace, *, caps=None, require_prompts=False):
    began, mark = time.monotonic(), trace.mark()
    fields = {}
    ok = False
    try:
        if name == 'initialize':
            init_result = await client.initialize()
            if caps is not None:
                capabilities = getattr(init_result, 'capabilities', None)
                caps['prompts'] = getattr(capabilities, 'prompts', None) is not None
        elif name == 'prompts/list':
            result = await client.list_prompts()
            names = [prompt.name for prompt in result.prompts]
            if not all(isinstance(prompt_name, str) and prompt_name.startswith('aom-') for prompt_name in names):
                raise ValueError('Prompt names must carry the aom- prefix.')
            if require_prompts and not names:
                raise ValueError('Required aom-* prompts are absent.')
            fields['prompts'] = len(names)
        else:
            result = await client.list_tools()
            if not set(TOOLS) <= {tool.name for tool in result.tools}:
                raise ValueError('Required tools are absent.')
            fields['tools'] = len(result.tools)
        ok = True
    except Exception as exc:
        fields.update(failure(exc))
        fields['retryable'] = transient_failure(exc)
    emit(context, name, 'ok' if ok else 'failed', time.monotonic() - began,
         **fields, **trace.since(mark))
    return ok


def tool_payload(result):
    for block in getattr(result, 'content', None) or ():
        if getattr(block, 'type', None) == 'text' and isinstance(getattr(block, 'text', None), str):
            return json.loads(block.text)
    structured = getattr(result, 'structured_content', None)
    if structured is not None:
        return structured
    return getattr(result, 'structuredContent', None)


async def operation(client, context, tool, args, trace):
    began = time.monotonic()
    mark = trace.mark()
    expected = args.get('expected_snapshot')
    fields = {'expected_snapshot': expected} if expected else {}
    outcome = 'failed'
    snapshot = None
    try:
        result = await client.call_tool(tool, args)
    except Exception as exc:
        fields.update(failure(exc))
        fields['retryable'] = transient_failure(exc)
    else:
        try:
            value = tool_payload(result)
            if value['tool'] != tool:
                raise ValueError()
            reported = value['snapshot']
            if isinstance(reported, str) and HASH.fullmatch(reported):
                snapshot = fields['snapshot'] = reported
            if value['status'] == 'error':
                code = value['error']['code']
                if code == 'snapshot_mismatch' and expected and snapshot and snapshot != expected:
                    outcome = 'rollover' if context['attempt'] == 1 else 'failed'
                    fields['reason'] = 'snapshot_mismatch'
                else:
                    fields['reason'] = code if code in ('invalid_argument', 'unavailable', 'not_found') else 'application_error'
            elif (value['status'] == 'ok' and not result.is_error and snapshot
                  and (not expected or snapshot == expected)):
                fields.update(validated_fields(tool, value['data']))
                outcome = 'ok'
            else:
                raise ValueError()
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            fields['reason'] = 'invalid_response'
    emit(context, tool, outcome, time.monotonic() - began, **fields, **trace.since(mark))
    return outcome, snapshot


async def sample(url, number, timeout, *, connect_timeout=None, context_extra=None, require_prompts=False):
    context = {'endpoint': url, 'sample': number, 'attempt': 1, **(context_extra or {})}
    began = time.monotonic()
    initialized = False
    ok = True
    trace = ProbeTrace()
    try:
        async with httpx2.AsyncClient(timeout=httpx2.Timeout(timeout, connect=connect_timeout or timeout),
                follow_redirects=False, verify=trace.ssl_context(),
                event_hooks={'request': [trace.request], 'response': [trace.response]}) as http:
            async with streamable_http_client(url, http_client=http, terminate_on_close=False) as (read, write):
                async with ClientSession(read, write, read_timeout_seconds=timeout) as client:
                    caps = {}
                    if not await setup_operation(client, context, 'initialize', trace, caps=caps):
                        for name in ('tools/list', *TOOLS):
                            emit(context, name, 'skipped', reason='initialization_failed')
                        return False
                    initialized = True
                    # call_tool otherwise fetches this implicitly after its first
                    # successful result, mislabelling a discovery timeout as a
                    # get_corpus_status timeout and combining their durations.
                    if not await setup_operation(client, context, 'tools/list', trace):
                        for name in TOOLS:
                            emit(context, name, 'skipped', reason='discovery_failed')
                        return False
                    if (caps.get('prompts') or require_prompts) and not await setup_operation(
                            client, context, 'prompts/list', trace, require_prompts=require_prompts):
                        for name in TOOLS:
                            emit(context, name, 'skipped', reason='prompts_discovery_failed')
                        return False
                    for attempt in (1, 2):
                        context['attempt'] = attempt
                        result, snapshot = await operation(client, context, TOOLS[0], {}, trace)
                        if result != 'ok':
                            for name in TOOLS[1:]:
                                emit(context, name, 'skipped', reason='status_failed')
                            return False
                        operations = (
                            ('search', {'query': 'Using AI Operations Manager', 'limit': 1}),
                            ('read_section', {'publication': 'AOM.Library', 'section': GUIDE}),
                        )
                        for name, args in operations:
                            result, _ = await operation(client, context, name, {**args, 'expected_snapshot': snapshot}, trace)
                            if result == 'rollover':
                                if name == 'search':
                                    emit(context, 'read_section', 'skipped', reason='retry_with_fresh_status')
                                break
                            if result != 'ok':
                                ok = False
                        else:
                            break
    except Exception as exc:
        emit(context, 'session' if initialized else 'initialize', 'failed', time.monotonic() - began,
             **failure(exc), retryable=transient_failure(exc), **trace.since(0))
        if not initialized:
            for name in TOOLS:
                emit(context, name, 'skipped', reason='initialization_failed')
        return False
    return ok


async def resilient_sample(url, number, args):
    """Bound the whole read-only session, retaining every failed network attempt."""
    began = time.monotonic()
    context = {'endpoint': url, 'sample': number, 'mode': args.mode,
               'observation_point': args.observation_point}
    attempts, ok, first_attempt_ok = 0, False, False
    records = []
    token = RECORDS.set(records)
    stop_reason = 'attempts_exhausted'
    try:
        async with asyncio.timeout(args.sample_timeout):
            for attempt in range(1, 3 if args.mode == 'operational' else 2):
                attempts = attempt
                mark = len(records)
                ok = await sample(url, number, args.timeout,
                                  connect_timeout=args.connect_timeout,
                                  context_extra={**context, 'network_attempt': attempt},
                                  require_prompts=getattr(args, 'require_prompts', False))
                if attempt == 1:
                    first_attempt_ok = ok
                if ok:
                    stop_reason = 'complete'
                    break
                failed = [r for r in records[mark:] if r['outcome'] == 'failed']
                if not failed or not all(r.get('retryable') is True for r in failed):
                    stop_reason = 'non_retryable_failure'
                    break
                if attempt == 2 or args.mode != 'operational':
                    break
                if time.monotonic() - began + args.retry_delay >= args.sample_timeout:
                    stop_reason = 'sample_deadline'
                    break
                emit({**context, 'network_attempt': attempt}, 'retry', 'scheduled',
                     reason='transient_read_transport_failure', delay_seconds=args.retry_delay)
                await asyncio.sleep(args.retry_delay)
    except TimeoutError:
        stop_reason = 'sample_deadline'
        emit({**context, 'network_attempt': attempts}, 'session', 'failed',
             time.monotonic() - began, reason='timeout', timeout_kind='sample_budget', retryable=False)
    finally:
        RECORDS.reset(token)
    failed = [r for r in records if r['outcome'] == 'failed']
    emit(context, 'sample_summary', 'ok' if ok else 'failed', time.monotonic() - began,
         first_attempt_ok=first_attempt_ok, network_attempts=attempts,
         recovered_after_retry=ok and attempts > 1,
         failed_operations=len(failed), stop_reason=stop_reason)
    return {'ok': ok, 'first_attempt_ok': first_attempt_ok,
            'recovered_after_retry': ok and attempts > 1}


async def monitor(url, args):
    start = time.monotonic()
    count = 0
    successes = first_successes = recovered = 0
    while True:
        tick = time.monotonic()
        count += 1
        result = await resilient_sample(url, count, args)
        successes += result['ok']
        first_successes += result['first_attempt_ok']
        recovered += result['recovered_after_retry']
        remaining = max(0.0, tick + args.interval - time.monotonic())
        if args.samples is not None and count >= args.samples:
            break
        if args.duration is not None and time.monotonic() + remaining >= start + args.duration:
            break
        await asyncio.sleep(remaining)
    emit({'endpoint': url, 'mode': args.mode, 'observation_point': args.observation_point},
         'endpoint_summary', 'ok' if successes == count else 'failed', time.monotonic() - start,
         samples=count, first_attempt_successes=first_successes, final_successes=successes,
         recovered_after_retry=recovered, failed_samples=count - successes,
         path_state='healthy' if first_successes == count else 'degraded' if successes else 'unavailable')
    return successes == count


async def run(args):
    return all(await asyncio.gather(*(monitor(url, args) for url in args.url)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', type=endpoint, action='append', help='Repeat for a second endpoint.')
    span = parser.add_mutually_exclusive_group(required=True)
    span.add_argument('--samples', type=int, help='Number of samples per endpoint.')
    span.add_argument('--duration', type=float, help='Start samples for this many seconds.')
    parser.add_argument('--interval', type=float, default=3, help='Seconds between sample starts (default 3).')
    parser.add_argument('--mode', choices=('diagnostic', 'operational'), default='diagnostic',
                        help='Diagnostic: no network retry. Operational: at most one safe-read retry.')
    parser.add_argument('--observation-point', choices=('client', 'independent', 'unspecified'), default='unspecified',
                        help='Keep user-path access separate from independent service observations.')
    parser.add_argument('--timeout', type=float,
                        help='Per-operation MCP deadline and HTTP phase limit: diagnostic 7s, operational 12s.')
    parser.add_argument('--connect-timeout', type=float, help='TCP/TLS phase limit; defaults to --timeout.')
    parser.add_argument('--sample-timeout', type=float, default=30,
                        help='Total session budget including one retry and its delay (default 30s).')
    parser.add_argument('--retry-delay', type=float, default=1, help='Delay before the single operational retry (default 1s).')
    parser.add_argument('--require-prompts', action='store_true',
                        help='Require prompts/list to return at least one aom-* prompt.')
    args = parser.parse_args(argv)
    args.timeout = args.timeout if args.timeout is not None else 12 if args.mode == 'operational' else 7
    args.connect_timeout = args.connect_timeout if args.connect_timeout is not None else args.timeout
    args.url = list(dict.fromkeys(args.url or ['https://operationsmanagement.tools/mcp']))
    if len(args.url) > 2 or any(not math.isfinite(v) or v <= 0 for v in
            (args.interval, args.timeout, args.connect_timeout, args.sample_timeout, args.retry_delay,
             args.duration if args.duration is not None else 1,
             args.samples if args.samples is not None else 1)):
        parser.error('Choose one or two endpoints and positive finite sampling limits.')
    if args.connect_timeout > args.timeout or args.retry_delay >= args.sample_timeout:
        parser.error('Connect timeout must fit the operation deadline; retry delay must fit the session budget.')
    # Transport libraries can log remote response bodies. The probe emits only bounded metadata.
    logging.disable(logging.CRITICAL)
    emit({'mode': args.mode, 'observation_point': args.observation_point}, 'run_metadata', 'started',
         probe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         timeout=args.timeout, connect_timeout=args.connect_timeout,
         sample_timeout=args.sample_timeout, retry_delay=args.retry_delay,
         requested_samples=args.samples, requested_duration=args.duration)
    return 0 if asyncio.run(run(args)) else 1


if __name__ == '__main__':
    raise SystemExit(main())
