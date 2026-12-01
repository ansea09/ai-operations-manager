#!/usr/bin/env python3
"""Sample a public MCP rollout. Write one bounded JSON record per operation to stdout."""
import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import hashlib
import json
import logging
import math
import re
import time
from urllib.parse import urlsplit

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

GUIDE = 'OM.G05'
HASH = re.compile(r'[a-f0-9]{64}')
TOOLS = ('get_corpus_status', 'search', 'read_section')
RPC_METHODS = ('initialize', 'notifications/initialized', 'tools/list', 'tools/call')


class ProbeTrace:
    """Bounded timings only: never retain arguments, headers or exception text."""

    def __init__(self):
        self.requests = []

    def mark(self):
        return len(self.requests)

    async def request(self, request):
        # Requests originate in this probe. Still allowlist labels rather than
        # copying arbitrary RPC names or arguments into an operational log.
        try:
            value = json.loads(request.content)
            if not isinstance(value, dict):
                value = {}
        except (ValueError, httpx.RequestNotRead):
            value = {}
        method = value.get('method')
        row = {'rpc_method': method if method in RPC_METHODS else 'other',
               'phase': 'waiting_for_transport', 'phases_ms': {}}
        if method == 'tools/call':
            params = value.get('params')
            name = params.get('name') if isinstance(params, dict) else None
            row['tool'] = name if name in TOOLS else 'other'
        began = time.monotonic()
        state = {'row': row, 'began': began, 'phase_start': began, 'finished': None}
        if len(self.requests) < 24:  # Two bounded attempts need at most 11 requests.
            self.requests.append(state)
        request.extensions['aom_probe'] = state

        async def trace(event, info):
            component, _, action = event.rpartition('.')
            name = component.rsplit('.', 1)[-1]
            if name not in {'connect_tcp', 'start_tls', 'send_request_headers',
                            'send_request_body', 'receive_response_headers', 'receive_response_body'}:
                return
            now = time.monotonic()
            if action == 'started':
                row['phase'] = name
                state['phase_start'] = now
            elif action in {'complete', 'failed'}:
                row['phases_ms'][name] = round((now - state['phase_start']) * 1000)
                if action == 'failed':
                    row['phase'] = name
                    row['transport_outcome'] = 'interrupted'
                    state['finished'] = now
                elif name == 'receive_response_body':
                    row['phase'] = 'complete'
                    state['finished'] = now
        request.extensions['trace'] = trace

    async def response(self, response):
        state = response.request.extensions['aom_probe']
        row = state['row']
        row['http_status'] = response.status_code
        row['headers_ms'] = round((time.monotonic() - state['began']) * 1000)
        if response.status_code == 202 and row['rpc_method'] == 'notifications/initialized':
            # MCP SDK 1.30 returns on 202 without consuming the HTTP stream.
            # Even an empty body must reach EOF to make HTTP/1.1 reusable.
            # Otherwise every first tool call pays for another TCP/TLS handshake.
            size = 0
            async for chunk in response.aiter_bytes():
                size += len(chunk)
                if size > 65536:
                    raise httpx.RemoteProtocolError('Notification response exceeds the probe limit.')
            row['phase'] = 'complete'
            state['finished'] = time.monotonic()

    def since(self, mark):
        now = time.monotonic()
        result = []
        for state in self.requests[mark:]:
            row = dict(state['row'], phases_ms=dict(state['row']['phases_ms']))
            end = state['finished'] if state['finished'] is not None else now
            row['elapsed_ms'] = round((end - state['began']) * 1000)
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


def failure(exc):
    if isinstance(exc, BaseExceptionGroup):
        return failure(exc.exceptions[0])
    for cls, kind in ((httpx.ConnectTimeout, 'connect'), (httpx.ReadTimeout, 'read'),
                      (httpx.WriteTimeout, 'write'), (httpx.PoolTimeout, 'pool'),
                      (TimeoutError, 'operation')):
        if isinstance(exc, cls):
            return {'reason': 'timeout', 'timeout_kind': kind}
    if getattr(getattr(exc, 'error', None), 'code', None) == 408:
        return {'reason': 'timeout', 'timeout_kind': 'mcp_response'}
    if isinstance(exc, httpx.HTTPStatusError):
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


async def setup_operation(client, context, name, trace):
    began, mark = time.monotonic(), trace.mark()
    fields = {}
    ok = False
    try:
        if name == 'initialize':
            await client.initialize()
        else:
            result = await client.list_tools()
            if not set(TOOLS) <= {tool.name for tool in result.tools}:
                raise ValueError('Required tools are absent.')
            fields['tools'] = len(result.tools)
        ok = True
    except Exception as exc:
        fields.update(failure(exc))
    emit(context, name, 'ok' if ok else 'failed', time.monotonic() - began,
         **fields, **trace.since(mark))
    return ok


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
    else:
        try:
            value = result.structuredContent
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
            elif (value['status'] == 'ok' and not result.isError and snapshot
                  and (not expected or snapshot == expected)):
                fields.update(validated_fields(tool, value['data']))
                outcome = 'ok'
            else:
                raise ValueError()
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            fields['reason'] = 'invalid_response'
    emit(context, tool, outcome, time.monotonic() - began, **fields, **trace.since(mark))
    return outcome, snapshot


async def sample(url, number, timeout):
    context = {'endpoint': url, 'sample': number, 'attempt': 1}
    began = time.monotonic()
    initialized = False
    ok = True
    trace = ProbeTrace()
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False,
                event_hooks={'request': [trace.request], 'response': [trace.response]}) as http:
            async with streamable_http_client(url, http_client=http, terminate_on_close=False) as (read, write, _):
                async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=timeout)) as client:
                    if not await setup_operation(client, context, 'initialize', trace):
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
             **failure(exc), **trace.since(0))
        if not initialized:
            for name in TOOLS:
                emit(context, name, 'skipped', reason='initialization_failed')
        return False
    return ok


async def monitor(url, args):
    start = time.monotonic()
    count = 0
    ok = True
    while True:
        tick = time.monotonic()
        count += 1
        if not await sample(url, count, args.timeout):
            ok = False
        remaining = max(0.0, tick + args.interval - time.monotonic())
        if args.samples is not None and count >= args.samples:
            break
        if args.duration is not None and time.monotonic() + remaining >= start + args.duration:
            break
        await asyncio.sleep(remaining)
    return ok


async def run(args):
    return all(await asyncio.gather(*(monitor(url, args) for url in args.url)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', type=endpoint, action='append', help='Repeat for a second endpoint.')
    span = parser.add_mutually_exclusive_group(required=True)
    span.add_argument('--samples', type=int, help='Number of samples per endpoint.')
    span.add_argument('--duration', type=float, help='Start samples for this many seconds.')
    parser.add_argument('--interval', type=float, default=3, help='Seconds between sample starts (default 3).')
    parser.add_argument('--timeout', type=float, default=7,
                        help='MCP response deadline and HTTP phase timeout in seconds (default 7). Includes TCP/TLS in the MCP wait; no automatic retry.')
    args = parser.parse_args()
    args.url = list(dict.fromkeys(args.url or ['https://operationsmanagement.tools/mcp']))
    if len(args.url) > 2 or any(not math.isfinite(v) or v <= 0 for v in
            (args.interval, args.timeout, args.duration if args.duration is not None else 1,
             args.samples if args.samples is not None else 1)):
        parser.error('Choose one or two endpoints and positive finite sampling limits.')
    # Transport libraries can log remote response bodies. The probe emits only bounded metadata.
    logging.disable(logging.CRITICAL)
    return 0 if asyncio.run(run(args)) else 1


if __name__ == '__main__':
    raise SystemExit(main())
