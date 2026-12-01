"""Observe real MCP SDK sequencing and connection reuse, including slow discovery."""
import asyncio
from contextlib import redirect_stdout
from datetime import timedelta
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx') is not None
if SDK:
    import httpx
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    spec = importlib.util.spec_from_file_location('probe_rollout',
        Path(__file__).resolve().parents[1] / 'scripts/probe_rollout.py')
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)


def rpc_result(value):
    method = value['method']
    if method == 'initialize':
        result = {'protocolVersion': '2025-11-25', 'capabilities': {'tools': {}},
                  'serverInfo': {'name': 'fixture', 'version': '1'}}
    elif method == 'tools/list':
        result = {'tools': [{'name': name, 'inputSchema': {'type': 'object'}} for name in probe.TOOLS]}
    else:
        raise AssertionError('Unexpected request')
    return {'jsonrpc': '2.0', 'id': value['id'], 'result': result}


@unittest.skipUnless(SDK, 'Install pinned serving dependencies to exercise the probe.')
class ProbeTests(unittest.IsolatedAsyncioTestCase):
    async def test_consuming_202_reuses_one_connection_with_actual_sdk(self):
        # This is a real HTTP/1.1 socket. ASGI/MockTransport cannot establish
        # whether a response reached EOF and returned its connection to the pool.
        connections = 0
        tasks = set()

        async def serve(reader, writer):
            nonlocal connections
            connections += 1
            task = asyncio.current_task()
            tasks.add(task)
            try:
                while True:
                    headers = await reader.readuntil(b'\r\n\r\n')
                    fields = dict(line.split(b':', 1) for line in headers.split(b'\r\n')[1:] if b':' in line)
                    length = int(next(v for k, v in fields.items() if k.lower() == b'content-length'))
                    value = json.loads(await reader.readexactly(length))
                    if value['method'] == 'notifications/initialized':
                        status, body = b'202 Accepted', b''
                    else:
                        status, body = b'200 OK', json.dumps(rpc_result(value)).encode()
                    writer.write(b'HTTP/1.1 ' + status + b'\r\nContent-Type: application/json\r\nContent-Length: '
                                 + str(len(body)).encode() + b'\r\n\r\n' + body)
                    await writer.drain()
            except (asyncio.IncompleteReadError, ConnectionError):
                pass
            finally:
                writer.close()
                await writer.wait_closed()
                tasks.discard(task)

        server = await asyncio.start_server(serve, '127.0.0.1', 0)
        url = 'http://127.0.0.1:' + str(server.sockets[0].getsockname()[1]) + '/mcp'
        try:
            # Same SDK and same empty 202: only EOF consumption differs.
            for consume, expected in ((False, 2), (True, 1)):
                before = connections
                trace = probe.ProbeTrace()
                hooks = {'request': [trace.request], 'response': [trace.response]} if consume else {}
                async with httpx.AsyncClient(event_hooks=hooks, timeout=2) as http:
                    async with streamable_http_client(url, http_client=http, terminate_on_close=False) as (read, write, _):
                        async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=2)) as client:
                            await client.initialize()
                            await client.list_tools()
                            await client.list_tools()
                self.assertEqual(expected, connections - before)
                if consume:
                    rows = trace.since(0)['http_requests']
                    self.assertEqual(1, sum('connect_tcp' in r['phases_ms'] for r in rows))
                    self.assertTrue(all(r['phase'] == 'complete' for r in rows))
        finally:
            server.close()
            await server.wait_closed()
            if tasks:
                await asyncio.gather(*tasks)

    async def test_slow_discovery_is_not_reported_as_status_timeout(self):
        methods = []

        async def handle(request):
            value = json.loads(request.content)
            methods.append(value['method'])
            if value['method'] == 'notifications/initialized':
                return httpx.Response(202)
            if value['method'] == 'tools/list':
                await asyncio.sleep(.2)
            return httpx.Response(200, json=rpc_result(value))

        base = httpx.AsyncClient
        def factory(**kwargs):
            return base(transport=httpx.MockTransport(handle), **kwargs)
        output = io.StringIO()
        with patch.object(probe.httpx, 'AsyncClient', factory), redirect_stdout(output):
            ok = await probe.sample('https://library.example/mcp', 1, .03)
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertFalse(ok)
        failed = [r for r in rows if r['outcome'] == 'failed']
        self.assertEqual(['tools/list'], [r['operation'] for r in failed])
        self.assertEqual('mcp_response', failed[0]['timeout_kind'])
        self.assertEqual('tools/list', failed[0]['http_requests'][-1]['rpc_method'])
        self.assertNotIn('tools/call', methods)
        self.assertEqual(set(probe.TOOLS), {r['operation'] for r in rows if r['outcome'] == 'skipped'})

    async def test_trace_distinguishes_tls_and_response_wait_without_private_data(self):
        trace = probe.ProbeTrace()
        request = httpx.Request('POST', 'https://library.example/mcp?secret-query',
            headers={'Authorization': 'secret-header'},
            json={'method': 'tools/call', 'params': {'name': 'search', 'arguments': {'query': 'private-query'}}})
        with patch.object(probe.time, 'monotonic', return_value=0):
            await trace.request(request)
            await request.extensions['trace']('connection.start_tls.started', {})
        with patch.object(probe.time, 'monotonic', return_value=6):
            await request.extensions['trace']('connection.start_tls.complete', {})
            await request.extensions['trace']('http11.receive_response_headers.started', {})
        with patch.object(probe.time, 'monotonic', return_value=7):
            result = trace.since(0)
        row = result['http_requests'][0]
        self.assertEqual(6000, row['phases_ms']['start_tls'])
        self.assertEqual('receive_response_headers', row['phase'])
        self.assertEqual(1000, row['phase_elapsed_ms'])
        serialized = json.dumps(result)
        for private in ('secret-query', 'secret-header', 'private-query', 'library.example'):
            self.assertNotIn(private, serialized)

    async def test_non_json_and_unknown_rpc_names_are_not_logged(self):
        trace = probe.ProbeTrace()
        for body in (b'private-invalid-json', b'{"method":"private-method"}', b'{"method":"tools/call","params":null}'):
            await trace.request(httpx.Request('POST', 'https://example.test', content=body))
        serialized = json.dumps(trace.since(0))
        self.assertNotIn('private-', serialized)

    async def test_notification_body_is_bounded(self):
        trace = probe.ProbeTrace()
        request = httpx.Request('POST', 'https://example.test', json={'method': 'notifications/initialized'})
        await trace.request(request)
        response = httpx.Response(202, content=b'x' * 65537, request=request)
        with self.assertRaises(httpx.RemoteProtocolError):
            await trace.response(response)

    async def test_timeout_types_and_group_do_not_retain_exception_text(self):
        for cls, kind in ((httpx.ConnectTimeout, 'connect'), (httpx.ReadTimeout, 'read'),
                          (httpx.PoolTimeout, 'pool'), (httpx.WriteTimeout, 'write'), (TimeoutError, 'operation')):
            self.assertEqual({'reason': 'timeout', 'timeout_kind': kind},
                             probe.failure(ExceptionGroup('private', [cls('private')])) )


if __name__ == '__main__':
    unittest.main()
