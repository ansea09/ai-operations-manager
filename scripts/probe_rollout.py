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
    if isinstance(exc, (TimeoutError, httpx.TimeoutException)) or getattr(getattr(exc, 'error', None), 'code', None) == 408:
        return {'reason': 'timeout'}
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


async def operation(client, context, tool, args):
    began = time.monotonic()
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
    emit(context, tool, outcome, time.monotonic() - began, **fields)
    return outcome, snapshot


async def sample(url, number, timeout):
    context = {'endpoint': url, 'sample': number, 'attempt': 1}
    began = time.monotonic()
    initialized = False
    ok = True
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as http:
            async with streamable_http_client(url, http_client=http, terminate_on_close=False) as (read, write, _):
                async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=timeout)) as client:
                    await client.initialize()
                    initialized = True
                    for attempt in (1, 2):
                        context['attempt'] = attempt
                        result, snapshot = await operation(client, context, TOOLS[0], {})
                        if result != 'ok':
                            for name in TOOLS[1:]:
                                emit(context, name, 'skipped', reason='status_failed')
                            return False
                        operations = (
                            ('search', {'query': 'Using AI Operations Manager', 'limit': 1}),
                            ('read_section', {'publication': 'AOM.Library', 'section': GUIDE}),
                        )
                        for name, args in operations:
                            result, _ = await operation(client, context, name, {**args, 'expected_snapshot': snapshot})
                            if result == 'rollover':
                                if name == 'search':
                                    emit(context, 'read_section', 'skipped', reason='retry_with_fresh_status')
                                break
                            if result != 'ok':
                                ok = False
                        else:
                            break
    except Exception as exc:
        emit(context, 'session' if initialized else 'initialize', 'failed', time.monotonic() - began, **failure(exc))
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
    parser.add_argument('--timeout', type=float, default=7, help='Seconds per request (default 7).')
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
