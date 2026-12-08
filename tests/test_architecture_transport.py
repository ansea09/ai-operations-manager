"""Actual official-SDK client integration; optional serving dependencies required.

Run with the pinned serving environment. The default stdlib test environment
skips these tests explicitly rather than claiming protocol checks were run.
"""
from contextlib import asynccontextmanager
import asyncio
from html.parser import HTMLParser
import importlib.util
import json
import logging
import os
from pathlib import Path
import shutil
import socket
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from aom.admission import record_disposition
from aom.build import build
from aom.common import sha256_bytes
from aom.library import TOOLS
from aom.store import activate

SDK_AVAILABLE = importlib.util.find_spec("mcp") is not None and importlib.util.find_spec("httpx2") is not None
if SDK_AVAILABLE:
    import httpx2
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from mcp.client.streamable_http import streamable_http_client
    from aom.server import create_app

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://localhost:8765"
SUBPROCESS_STARTUP_TIMEOUT = 20


class CapturedLogs(logging.Handler):
    def __init__(self):
        super().__init__()
        self.messages = []
    def emit(self, record):
        self.messages.append(self.format(record))


class CanonicalTextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "pre" and dict(attrs).get("id") == "canonical-text":
            self.active = True
    def handle_endtag(self, tag):
        if tag == "pre":
            self.active = False
    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


@unittest.skipUnless(SDK_AVAILABLE, "Install the pinned optional serving dependencies to run actual MCP transports.")
class ArchitectureTransportTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        shutil.copytree(ROOT / "examples/i1/s1", self.source)
        body = self.source / "corpus/en/FIX.P01.md"
        body.write_bytes(body.read_bytes() + '\nLiteral <section> &amp; "quote" 🚀\r\n'.encode())
        self.store = self.root / "store"
        self.manifest = build(self.source, Path("selection.json"), self.store)
        self.snapshot = self.manifest["snapshot"]
        self.pattern = next(u for u in self.manifest["units"] if u["id"] == "FIX.P01")
        self.text = body.read_bytes().decode("utf-8")
        activate(self.store, self.snapshot, None)
        self.app = create_app(self.store)

    def factory(self, *, headers=None, timeout=None, auth=None):
        return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app),
                                 headers=headers, timeout=timeout, auth=auth)

    @asynccontextmanager
    async def session(self):
        async with self.app.router.lifespan_context(self.app):
            async with self.factory(timeout=httpx2.Timeout(5)) as http:
                async with streamable_http_client(BASE_URL + "/mcp", http_client=http) as (read, write):
                    async with ClientSession(read, write, read_timeout_seconds=5) as client:
                        await client.initialize()
                        yield client

    def web_client(self):
        return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=BASE_URL)

    def read_arguments(self, snapshot=None, **kwargs):
        return dict(pattern_id=self.pattern["id"], expected_snapshot=snapshot or self.snapshot, **kwargs)

    async def web_unit(self, client, snapshot=None):
        return await client.get("/unit/" + self.pattern["id"], params={
            "publication": self.pattern["publication"], "snapshot": snapshot or self.snapshot})

    def application_result(self, response, expected_status="ok"):
        self.assertIsNone(response.structured_content)
        self.assertEqual(1, len(response.content), response)
        result = json.loads(response.content[0].text)
        self.assertIsInstance(result, dict, response)
        self.assertEqual(expected_status, result["status"], result)
        self.assertEqual(expected_status != "ok", response.is_error)
        return result

    async def test_http_sdk_discovers_eight_read_only_tools_and_reads_canonical_text(self):
        async with self.session() as client:
            discovered = await client.list_tools()
            self.assertEqual(TOOLS, {tool.name for tool in discovered.tools})
            for tool in discovered.tools:
                self.assertTrue(tool.annotations.read_only_hint)
                self.assertFalse(tool.annotations.destructive_hint)
                self.assertEqual("object", tool.input_schema["type"])
            complete = self.application_result(await client.call_tool("read_pattern", self.read_arguments()))
            self.assertEqual(self.snapshot, complete["snapshot"])
            self.assertEqual(self.text, complete["data"]["text"])
            self.assertTrue(complete["data"]["complete"])
            split = self.text.index("🚀") + 1
            first = self.application_result(await client.call_tool("read_pattern", self.read_arguments(limit=split)))["data"]
            last = self.application_result(await client.call_tool("read_pattern", self.read_arguments(offset=first["next_offset"])))["data"]
            self.assertEqual(self.text, first["text"] + last["text"])
            self.assertEqual(first["content_sha256"], last["content_sha256"])
            async with self.web_client() as web:
                page = await self.web_unit(web)
                self.assertEqual(200, page.status_code, page.text)
                self.assertEqual(self.snapshot, page.headers["X-AOM-Snapshot"])
                parsed = CanonicalTextParser()
                parsed.feed(page.text)
                self.assertEqual(complete["data"]["text"], "".join(parsed.parts))
                self.assertIn("&lt;section&gt;", page.text)
                self.assertIn("default-src 'none'", page.headers["Content-Security-Policy"])

    async def test_http_sdk_executes_all_operations_and_snapshot_switch_is_coherent(self):
        async with self.session() as client:
            calls = [
                ("get_corpus_status", {}),
                ("list_publications", {}),
                ("get_table_of_contents", {"publication": self.pattern["publication"], "expected_snapshot": self.snapshot}),
                ("search", {"query": "queue", "limit": 1}),
                ("read_pattern", self.read_arguments()),
                ("read_section", {"publication": self.pattern["publication"], "section": self.pattern["id"], "expected_snapshot": self.snapshot}),
                ("read_materials", {"publication": self.pattern["publication"], "units": [self.pattern["id"]], "expected_snapshot": self.snapshot}),
                ("backlinks", {"id": self.pattern["id"], "expected_snapshot": self.snapshot}),
            ]
            before = {str(path.relative_to(self.store)): sha256_bytes(path.read_bytes()) for path in self.store.rglob("*") if path.is_file()}
            for tool, arguments in calls:
                with self.subTest(tool=tool):
                    self.application_result(await client.call_tool(tool, arguments))
            after = {str(path.relative_to(self.store)): sha256_bytes(path.read_bytes()) for path in self.store.rglob("*") if path.is_file()}
            self.assertEqual(before, after, "Read-only MCP operations modified the store")
            second = build(ROOT / "examples/i1/s2", Path("selection.json"), self.store)
            activate(self.store, second["snapshot"], self.snapshot)
            stale = self.application_result(await client.call_tool("read_pattern", self.read_arguments()), "error")
            self.assertEqual("snapshot_mismatch", stale["error"]["code"])
            fresh = self.application_result(await client.call_tool("get_corpus_status", {}))
            self.assertEqual(second["snapshot"], fresh["snapshot"])
            async with self.web_client() as web:
                stale_page = await self.web_unit(web)
                self.assertEqual(409, stale_page.status_code)
                self.assertEqual(second["snapshot"], stale_page.headers["X-AOM-Snapshot"])
                fresh_page = await self.web_unit(web, second["snapshot"])
                self.assertEqual(200, fresh_page.status_code)
                self.assertEqual(second["snapshot"], fresh_page.headers["X-AOM-Snapshot"])

    async def test_http_boundaries_reject_admin_routes_foreign_origins_and_large_bodies(self):
        async with self.app.router.lifespan_context(self.app):
            async with self.web_client() as client:
                for path in ("/activate", "/rollback", "/disposition", "/admin"):
                    with self.subTest(path=path):
                        self.assertEqual(404, (await client.post(path, json={})).status_code)
                self.assertEqual(405, (await client.post("/status", json={})).status_code)
                for path in ("/", "/mcp"):
                    with self.subTest(path=path):
                        self.assertEqual(400, (await client.get(path, headers={"Host": "foreign.example"})).status_code)
                        self.assertEqual(403, (await client.get(path, headers={"Origin": "https://foreign.example"})).status_code)
                        self.assertEqual(403, (await client.get(path, headers={"Origin": "http://localhost.foreign.example"})).status_code)
                marker = "PRIVATE_BODY_MARKER"
                large = await client.post("/mcp", content=marker + "x" * 65536,
                                          headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
                self.assertEqual(413, large.status_code)
                self.assertNotIn(marker, large.text)
                async def chunks():
                    yield b"x" * 32768
                    yield b"y" * 32768
                    yield b"z"
                chunked = await client.post("/mcp", content=chunks(),
                    headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
                self.assertEqual(413, chunked.status_code)

    async def test_invalid_tool_arguments_do_not_echo_private_input(self):
        marker = "PRIVATE_ARGUMENT_MARKER"
        async with self.session() as client:
            bad = self.application_result(await client.call_tool("read_pattern", {
                "pattern_id": "../" + marker, "expected_snapshot": self.snapshot}), "error")
            self.assertEqual("invalid_argument", bad["error"]["code"])
            self.assertNotIn(marker, json.dumps(bad))
            handler = CapturedLogs()
            with patch.object(logging.getLogger(), "handlers", [handler]):
                unknown = await client.call_tool("unsupported_" + marker, {})
            self.assertTrue(unknown.is_error)
            self.assertNotIn(marker, str(unknown))
            self.assertNotIn(marker, "\n".join(handler.messages))

    async def test_malformed_protocol_diagnostics_do_not_echo_submitted_values(self):
        marker = "PRIVATE_PROTOCOL_MARKER"
        handler = CapturedLogs()
        async with self.app.router.lifespan_context(self.app):
            async with self.web_client() as client:
                with patch.object(logging.getLogger(), "handlers", [handler]):
                    malformed = await client.post("/mcp", json={"jsonrpc": marker, "id": 1, "method": "ping"},
                        headers={"Accept": "application/json, text/event-stream"})
                    unsupported = await client.post("/mcp", json={"jsonrpc": "2.0", "id": 2, "method": marker, "params": {}},
                        headers={"Accept": "application/json, text/event-stream"})
                self.assertNotIn(marker, malformed.text)
                self.assertNotIn(marker, unsupported.text)
                self.assertNotIn(marker, "\n".join(handler.messages))
                self.assertIn("error", malformed.json())
                self.assertIn("error", unsupported.json())

    async def test_live_disposition_controls_site_and_mcp_with_warm_handle(self):
        async with self.session() as client:
            self.application_result(await client.call_tool("read_pattern", self.read_arguments()))
            record_disposition(self.store, self.snapshot, "withdrawn_from_discovery", reason="Synthetic withdrawal test.",
                               decision_ref="test:withdraw", expected_revision=0)
            hidden = self.application_result(await client.call_tool("search", {"query": "queue"}), "error")
            self.assertEqual("unavailable", hidden["error"]["code"])
            self.application_result(await client.call_tool("read_pattern", self.read_arguments()))
            async with self.web_client() as web:
                self.assertEqual(503, (await web.get("/search", params={"q": "queue"})).status_code)
                readable = await self.web_unit(web)
                self.assertEqual(200, readable.status_code)
                parsed = CanonicalTextParser()
                parsed.feed(readable.text)
                self.assertEqual(self.text, "".join(parsed.parts))
                self.assertNotIn('Browse the catalogue', readable.text)
                record_disposition(self.store, self.snapshot, "unavailable", reason="Synthetic removal test.",
                                   decision_ref="test:remove", expected_revision=1)
                self.assertEqual(503, (await self.web_unit(web)).status_code)
            blocked = self.application_result(await client.call_tool("read_pattern", self.read_arguments()), "error")
            self.assertEqual("unavailable", blocked["error"]["code"])
            self.assertEqual({"reason": "snapshot_revoked"}, blocked["error"]["details"])
            self.assertIn("client_guidance", blocked)

    async def test_g01_single_block_envelope_and_prompts_get_invalid_params(self):
        from mcp import MCPError
        from scripts.check_engineering_contracts import validate

        schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())
        marker = "PRIVATE_PROMPT_SECRET_42"
        async with self.session() as client:
            ok_calls = [
                ("get_corpus_status", {}),
                ("list_publications", {}),
                ("get_table_of_contents", {"publication": self.pattern["publication"], "expected_snapshot": self.snapshot}),
                ("search", {"query": "queue", "limit": 1}),
                ("read_pattern", self.read_arguments()),
                ("read_section", {"publication": self.pattern["publication"], "section": self.pattern["id"], "expected_snapshot": self.snapshot}),
                ("read_materials", {"publication": self.pattern["publication"], "units": [self.pattern["id"]], "expected_snapshot": self.snapshot}),
                ("backlinks", {"id": self.pattern["id"], "expected_snapshot": self.snapshot}),
            ]
            for tool, arguments in ok_calls:
                with self.subTest(ok_tool=tool):
                    res = await client.call_tool(tool, arguments)
                    self.assertEqual(1, len(res.content))
                    self.assertIsNone(res.structured_content)
                    # bridge_reduce reads content[-1].text: single block preserves data and guidance.
                    reduced = json.loads(res.content[-1].text)
                    self.assertEqual("ok", reduced["status"])
                    self.assertIn("data", reduced)
                    self.assertEqual([], validate(reduced, schema["$defs"]["response"], schema))
                    if tool == "get_corpus_status":
                        self.assertIn("client_guidance", reduced)
                        self.assertIn("editorial_guidance", reduced)
            error_calls = [
                ("read_pattern", {"pattern_id": self.pattern["id"], "expected_snapshot": "0" * 64}, "snapshot_mismatch"),
                ("read_pattern", {"pattern_id": "FIX.M01", "expected_snapshot": self.snapshot}, "invalid_argument"),
                ("search", {"query": "z" * 513, "expected_snapshot": self.snapshot}, "invalid_argument"),
                ("read_pattern", {"pattern_id": "FIX.UNKNOWN", "expected_snapshot": self.snapshot}, "not_found"),
            ]
            for tool, arguments, expected_code in error_calls:
                with self.subTest(error_tool=tool, code=expected_code):
                    res = await client.call_tool(tool, arguments)
                    self.assertTrue(res.is_error)
                    self.assertEqual(1, len(res.content))
                    self.assertIsNone(res.structured_content)
                    reduced = json.loads(res.content[-1].text)
                    self.assertEqual(expected_code, reduced["error"]["code"])
                    self.assertEqual([], validate(reduced, schema["$defs"]["response"], schema))
            for prompt_name, prompt_args in (
                ("aom-unknown-" + marker, None),
                ("aom-plan-day", {"mode": "demo", "extra": marker}),
                ("aom-plan-day", {"mode": marker}),
            ):
                with self.subTest(prompt=prompt_name, args=prompt_args):
                    with self.assertRaises(MCPError) as ctx:
                        await client.get_prompt(prompt_name, prompt_args)
                    self.assertEqual(-32602, ctx.exception.error.code)
                    self.assertNotIn(marker, str(ctx.exception))

    async def test_malformed_stdio_message_has_safe_diagnostics_and_keeps_session_usable(self):
        marker = "PRIVATE_STDIO_PROTOCOL_MARKER"
        process = await asyncio.create_subprocess_exec(sys.executable, "-B", "-m", "aom", "stdio",
            "--store", str(self.store), cwd=ROOT,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            initial = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
                "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "malformed-input-test", "version": "1"}}}
            process.stdin.write(json.dumps(initial).encode() + b"\n")
            await process.stdin.drain()
            initialized = json.loads(await asyncio.wait_for(process.stdout.readline(), SUBPROCESS_STARTUP_TIMEOUT))
            self.assertEqual(1, initialized["id"])
            lines = [
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": marker, "id": 2, "method": "ping"},
                {"jsonrpc": "2.0", "id": 4, "method": marker, "params": {}},
                {"jsonrpc": "2.0", "id": 3, "method": "ping"},
            ]
            process.stdin.write(("\n".join(json.dumps(line) for line in lines) + "\n").encode())
            await process.stdin.drain()
            received = []
            for _ in range(4):
                line = await asyncio.wait_for(process.stdout.readline(), 5)
                self.assertTrue(line, "Stdio stopped before the follow-up ping")
                received.append(line.decode())
                if json.loads(line).get("id") == 3:
                    break
            else:
                self.fail("Stdio did not answer the follow-up ping")
            process.stdin.close()
            rest, diagnostic = await asyncio.wait_for(process.communicate(), 5)
            self.assertEqual(0, process.returncode)
            self.assertNotIn(marker, "".join(received) + rest.decode() + diagnostic.decode())
        finally:
            if process.returncode is None:
                process.kill()
                await process.wait()

    async def test_actual_loopback_http_subprocess_serves_an_sdk_client(self):
        # Ask the OS for an unused loopback port; no service survives this test.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        process = await asyncio.create_subprocess_exec(sys.executable, "-B", "-m", "aom", "serve",
            "--store", str(self.store), "--port", str(port), cwd=ROOT,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            async with httpx2.AsyncClient(timeout=httpx2.Timeout(2), trust_env=False) as http:
                deadline = time.monotonic() + SUBPROCESS_STARTUP_TIMEOUT
                while time.monotonic() < deadline:
                    if process.returncode is not None:
                        self.fail("The loopback server exited before readiness")
                    try:
                        ready = await http.get(url + "/status")
                        if ready.status_code == 200:
                            break
                    except httpx2.TransportError:
                        pass
                    await asyncio.sleep(0.05)
                else:
                    self.fail("The loopback server did not become ready")
                async with streamable_http_client(url + "/mcp", http_client=http) as (read, write):
                    async with ClientSession(read, write, read_timeout_seconds=5) as client:
                        await client.initialize()
                        self.assertEqual(TOOLS, {tool.name for tool in (await client.list_tools()).tools})
                        response = self.application_result(await client.call_tool("read_pattern", self.read_arguments()))
                        self.assertEqual(self.text, response["data"]["text"])
                        self.assertEqual(self.snapshot, response["snapshot"])
        finally:
            if process.returncode is None:
                process.terminate()
            try:
                await asyncio.wait_for(process.communicate(), 5)
            except TimeoutError:
                process.kill()
                await process.communicate()

    async def test_stdio_subprocess_client_works_without_model_credentials(self):
        environment = {key: value for key, value in os.environ.items()
                       if not any(provider in key.upper() for provider in ("OPENAI", "ANTHROPIC", "GEMINI", "GOOGLE_API", "AZURE_OPENAI"))}
        parameters = StdioServerParameters(command=sys.executable,
            args=["-B", "-m", "aom", "stdio", "--store", str(self.store)], env=environment, cwd=ROOT)
        with tempfile.TemporaryFile(mode="w+") as errors:
            async with stdio_client(parameters, errlog=errors) as (read, write):
                async with ClientSession(read, write, read_timeout_seconds=SUBPROCESS_STARTUP_TIMEOUT) as client:
                    await client.initialize()
                    self.assertEqual(TOOLS, {tool.name for tool in (await client.list_tools()).tools})
                    result = self.application_result(await client.call_tool("read_pattern", self.read_arguments()))
                    self.assertEqual(self.text, result["data"]["text"])
                    result = self.application_result(await client.call_tool("search", {"query": "queue"}))
                    self.assertTrue(result["data"]["results"])
                    unknown = await client.call_tool("unsupported_PRIVATE_STDIO_MARKER", {})
                    self.assertTrue(unknown.is_error)
            errors.seek(0)
            diagnostic = errors.read()
            self.assertNotIn(self.text, diagnostic)
            self.assertNotIn("PRIVATE_STDIO_MARKER", diagnostic)


if __name__ == "__main__":
    unittest.main()
