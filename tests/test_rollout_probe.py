"""Observe real MCP SDK sequencing and connection reuse, including slow discovery."""
import asyncio
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import importlib.util
import hashlib
import io
import ipaddress
import json
from pathlib import Path
import ssl
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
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
    def settings(self, **overrides):
        return SimpleNamespace(**{'mode': 'operational', 'observation_point': 'client',
            'timeout': .2, 'connect_timeout': .1, 'sample_timeout': 2,
            'retry_delay': .01, **overrides})

    def tool_reply(self, value, *, bad_digest=False):
        if value['method'] != 'tools/call':
            return rpc_result(value)
        name = value['params']['name']
        text = 'Usage guide fixture'
        data = {'completeness': {'available_units': 40}} if name == 'get_corpus_status' else (
            {'results': [{'id': probe.GUIDE}]} if name == 'search' else
            {'id': probe.GUIDE, 'text': text, 'complete': True, 'offset': 0,
             'next_offset': None, 'total_characters': len(text),
             'content_sha256': 'bad' if bad_digest else hashlib.sha256(text.encode()).hexdigest()})
        content = {'tool': name, 'status': 'ok', 'snapshot': 'a' * 64, 'data': data}
        return {'jsonrpc': '2.0', 'id': value['id'], 'result': {
            'content': [{'type': 'text', 'text': json.dumps(content)}]}}

    async def fixture_probe(self, *, failures=1, mode='operational', bad_digest=False,
                            slow=False, sample_timeout=2):
        calls = []
        initializations = 0

        async def handle(request):
            nonlocal initializations
            value = json.loads(request.content)
            calls.append(value['method'])
            if value['method'] == 'initialize':
                initializations += 1
                if initializations <= failures:
                    raise httpx2.ConnectTimeout('private diagnostic detail')
            if slow:
                await asyncio.sleep(1)
            if value['method'] == 'notifications/initialized':
                return httpx2.Response(202)
            return httpx2.Response(200, json=self.tool_reply(value, bad_digest=bad_digest))

        base = httpx2.AsyncClient
        def factory(**kwargs):
            return base(transport=httpx2.MockTransport(handle), **kwargs)
        output = io.StringIO()
        start = time.monotonic()
        with patch.object(probe.httpx2, 'AsyncClient', factory), redirect_stdout(output):
            result = await probe.resilient_sample('https://library.example/mcp', 1,
                self.settings(mode=mode, sample_timeout=sample_timeout))
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        return result, rows, initializations, time.monotonic() - start

    async def test_one_transient_failure_recovers_and_preserves_the_first_error(self):
        result, rows, starts, _ = await self.fixture_probe()
        self.assertTrue(result['ok'])
        self.assertFalse(result['first_attempt_ok'])
        self.assertTrue(result['recovered_after_retry'])
        self.assertEqual(2, starts)
        failures = [r for r in rows if r['outcome'] == 'failed']
        self.assertTrue(failures)
        self.assertTrue(all(r['network_attempt'] == 1 for r in failures))
        final = rows[-1]
        self.assertEqual('sample_summary', final['operation'])
        self.assertEqual(2, final['network_attempts'])
        self.assertTrue(final['recovered_after_retry'])
        self.assertEqual('client', final['observation_point'])
        self.assertNotIn('private diagnostic detail', json.dumps(rows))

    async def test_diagnostic_mode_does_not_retry(self):
        result, rows, starts, _ = await self.fixture_probe(mode='diagnostic')
        self.assertFalse(result['ok'])
        self.assertEqual(1, starts)
        self.assertFalse(any(r['operation'] == 'retry' for r in rows))

    async def test_no_third_attempt_after_repeated_transport_failures(self):
        result, rows, starts, _ = await self.fixture_probe(failures=10)
        self.assertFalse(result['ok'])
        self.assertEqual(2, starts)
        self.assertEqual(2, rows[-1]['network_attempts'])

    async def test_invalid_content_is_not_retried_or_mistaken_for_a_network_error(self):
        result, rows, starts, _ = await self.fixture_probe(failures=0, bad_digest=True)
        self.assertFalse(result['ok'])
        self.assertEqual(1, starts)
        self.assertEqual('non_retryable_failure', rows[-1]['stop_reason'])
        self.assertTrue(any(r.get('reason') == 'invalid_response' for r in rows))

    async def test_whole_session_deadline_includes_wait_and_cleanup(self):
        result, rows, starts, elapsed = await self.fixture_probe(failures=0, slow=True, sample_timeout=.05)
        self.assertFalse(result['ok'])
        self.assertEqual(1, starts)
        self.assertLess(elapsed, .5)
        self.assertEqual('sample_deadline', rows[-1]['stop_reason'])
        self.assertTrue(any(r.get('timeout_kind') == 'sample_budget' for r in rows))

    async def test_certificate_application_and_mixed_group_failures_are_not_retryable(self):
        cert = ssl.SSLCertVerificationError('private certificate detail')
        wrapped = httpx2.ConnectError('private URL')
        wrapped.__cause__ = cert
        for error in [wrapped, ValueError('bad content'), httpx2.PoolTimeout('capacity'),
                      ExceptionGroup('mixed', [httpx2.ConnectTimeout('temporary'), cert])]:
            self.assertFalse(probe.transient_failure(error))

    async def test_stalled_tls_keeps_actual_peer_and_client_hello(self):
        stopped = asyncio.Event()
        accepted = asyncio.get_running_loop().create_future()
        tasks = set()

        async def serve(reader, writer):
            task = asyncio.current_task()
            tasks.add(task)
            try:
                header = await reader.readexactly(5)
                self.assertEqual(22, header[0])  # TLS handshake record.
                accepted.set_result(reader)
                await stopped.wait()  # Intentionally send no ServerHello.
            finally:
                writer.close()
                await writer.wait_closed()
                tasks.discard(task)

        server = await asyncio.start_server(serve, '127.0.0.1', 0)
        port = server.sockets[0].getsockname()[1]
        output = io.StringIO()
        try:
            with redirect_stdout(output):
                # Cancel mid-handshake before the HTTP client's connect timeout.
                ok = await probe.sample(f'https://127.0.0.1:{port}/mcp', 1, .2, connect_timeout=2)
            self.assertFalse(ok)
            self.assertTrue(accepted.done())
            # Drain the rest of ClientHello and require EOF from the client
            # before shutting down the server.
            await asyncio.wait_for(accepted.result().read(), timeout=1)
            rows = [json.loads(line) for line in output.getvalue().splitlines()]
            request = next(r for r in rows if r['outcome'] == 'failed')['http_requests'][0]
            self.assertEqual({'ip': '127.0.0.1', 'port': port, 'ip_version': 4}, request['peer'])
            self.assertEqual('start_tls', request['phase'])
            messages = request['tls']['messages']
            self.assertTrue(any(m['direction'] == 'write' and m['message'] == 'client_hello' for m in messages))
            self.assertFalse(any(m['direction'] == 'read' for m in messages))
            self.assertNotIn('version', request['tls'])  # No invented negotiation.
            self.assertEqual(ssl.CERT_REQUIRED, request['tls']['verify_mode'])
            self.assertTrue(request['tls']['check_hostname'])
        finally:
            stopped.set()
            server.close()
            await server.wait_closed()
            if tasks:
                await asyncio.gather(*tasks)

    async def test_real_verified_tls_records_negotiation_and_certificate_digest(self):
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        key = ec.generate_private_key(ec.SECP256R1())
        name = x509.Name([x509.NameAttribute(x509.oid.NameOID.COMMON_NAME, 'private-fixture-subject')])
        now = datetime.now(timezone.utc)
        cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
                .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(minutes=1))
                .not_valid_after(now + timedelta(days=1))
                .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address('127.0.0.1'))]), False)
                .sign(key, hashes.SHA256()))
        tasks = set()

        async def serve(reader, writer):
            task = asyncio.current_task()
            tasks.add(task)
            try:
                headers = await reader.readuntil(b'\r\n\r\n')
                length = next(int(line.split(b':', 1)[1]) for line in headers.lower().splitlines()
                              if line.startswith(b'content-length:'))
                await reader.readexactly(length)
                writer.write(b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{}')
                await writer.drain()
            finally:
                writer.close()
                try:
                    await writer.wait_closed()
                except ConnectionError:
                    pass
                tasks.discard(task)

        with tempfile.TemporaryDirectory() as directory:
            cert_path, key_path = Path(directory) / 'cert.pem', Path(directory) / 'key.pem'
            cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
            key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            server_context.load_cert_chain(cert_path, key_path)
            server_context.set_alpn_protocols(['http/1.1'])
            trace = probe.ProbeTrace()
            with patch.dict('os.environ', SSL_CERT_FILE=str(cert_path)):
                verify = trace.ssl_context()
            server = await asyncio.start_server(serve, '127.0.0.1', 0, ssl=server_context)
            port = server.sockets[0].getsockname()[1]
            try:
                async with httpx2.AsyncClient(verify=verify, timeout=2,
                        event_hooks={'request': [trace.request], 'response': [trace.response]}) as client:
                    await client.post(f'https://127.0.0.1:{port}/mcp', json={'method': 'initialize'})
            finally:
                server.close()
                await server.wait_closed()
                if tasks:
                    await asyncio.gather(*tasks)
        row = trace.since(0)['http_requests'][0]
        self.assertEqual('127.0.0.1', row['peer']['ip'])
        tls = row['tls']
        self.assertIn(tls['version'], ('TLSv1.2', 'TLSv1.3'))
        self.assertTrue(tls['cipher'])
        self.assertEqual('http/1.1', tls['alpn'])
        self.assertEqual(cert.fingerprint(hashes.SHA256()).hex(), tls['certificate_sha256'])
        self.assertTrue(any(m['direction'] == 'read' and m['message'] == 'server_hello' for m in tls['messages']))
        self.assertTrue(any(m['direction'] == 'read' and m['message'] == 'finished' for m in tls['messages']))
        self.assertNotIn('private-fixture-subject', json.dumps(row))
        self.assertNotIn('PRIVATE KEY', json.dumps(row))

    async def test_handshake_payloads_are_ignored_and_message_log_is_bounded(self):
        trace = probe.ProbeTrace()
        request = httpx2.Request('POST', 'https://example.test', json={'method': 'initialize'})
        await trace.request(request)
        await request.extensions['trace']('connection.start_tls.started', {})
        for _ in range(50):
            trace.tls_message(None, 'read', 0x304, 22, 11, b'private-certificate-payload')
        result = trace.since(0)
        tls = result['http_requests'][0]['tls']
        self.assertEqual(32, len(tls['messages']))
        self.assertTrue(tls['messages_truncated'])
        self.assertNotIn('private-', json.dumps(result))
        trace.active_tls['row']['tls']['messages'].clear()
        self.assertEqual(32, len(tls['messages']))  # Snapshot remains immutable.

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
                async with httpx2.AsyncClient(event_hooks=hooks, timeout=2) as http:
                    async with streamable_http_client(url, http_client=http, terminate_on_close=False) as (read, write):
                        async with ClientSession(read, write, read_timeout_seconds=2) as client:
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
            if value['method'] in ('notifications/initialized', 'notifications/cancelled'):
                return httpx2.Response(202)
            if value['method'] == 'tools/list':
                await asyncio.sleep(.2)
            return httpx2.Response(200, json=rpc_result(value))

        base = httpx2.AsyncClient
        def factory(**kwargs):
            return base(transport=httpx2.MockTransport(handle), **kwargs)
        output = io.StringIO()
        with patch.object(probe.httpx2, 'AsyncClient', factory), redirect_stdout(output):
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
        request = httpx2.Request('POST', 'https://library.example/mcp?secret-query',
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
            await trace.request(httpx2.Request('POST', 'https://example.test', content=body))
        serialized = json.dumps(trace.since(0))
        self.assertNotIn('private-', serialized)

    async def test_notification_body_is_bounded(self):
        trace = probe.ProbeTrace()
        request = httpx2.Request('POST', 'https://example.test', json={'method': 'notifications/initialized'})
        await trace.request(request)
        response = httpx2.Response(202, content=b'x' * 65537, request=request)
        with self.assertRaises(httpx2.RemoteProtocolError):
            await trace.response(response)

    async def test_timeout_types_and_group_do_not_retain_exception_text(self):
        for cls, kind in ((httpx2.ConnectTimeout, 'connect'), (httpx2.ReadTimeout, 'read'),
                          (httpx2.PoolTimeout, 'pool'), (httpx2.WriteTimeout, 'write'), (TimeoutError, 'operation')):
            self.assertEqual({'reason': 'timeout', 'timeout_kind': kind},
                             probe.failure(ExceptionGroup('private', [cls('private')])) )

    def test_tool_payload_reads_text_content_and_falls_back_to_structured_content(self):
        payload = {'tool': 'get_corpus_status', 'status': 'ok', 'snapshot': 'a' * 64, 'data': {}}
        text_only = SimpleNamespace(content=[SimpleNamespace(type='text', text=json.dumps(payload))],
                                    structured_content=None)
        self.assertEqual(payload, probe.tool_payload(text_only))
        legacy_only = SimpleNamespace(content=[], structured_content=payload)
        self.assertEqual(payload, probe.tool_payload(legacy_only))
        self.assertIsNone(probe.tool_payload(SimpleNamespace(content=[], structured_content=None)))


if __name__ == '__main__':
    unittest.main()
