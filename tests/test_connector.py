"""No real accounts, signing keys, product services or operator configuration are used."""
import asyncio
import json
import secrets
import unittest
from dataclasses import replace
from contextlib import AsyncExitStack, asynccontextmanager
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from starlette.applications import Starlette
from starlette.testclient import TestClient

from ecosystem.common import Denied, Principal
from ecosystem.connector import Connector, NAME, POLICY_TOOL, Project, contribution_policy, gateway_policy, registry
from ecosystem.proof import Verifier, sign
from ecosystem.provider import Input, Tool, project_server


def actor():
    return Principal(account=secrets.token_hex(12), sub=secrets.token_hex(12), binding=secrets.token_hex(32),
                     manage=True, agent=False)


class ProofTest(unittest.IsolatedAsyncioTestCase):
    async def test_gateway_can_contribute_without_calling_itself(self):
        with patch.dict('os.environ', {}, clear=True):
            hub = Connector(None, None, {}, own_policy=gateway_policy())
        result = await hub.call({}, POLICY_TOOL, {'project': 'ecosystem'})
        self.assertEqual(result.structuredContent['repository'], 'facetoplace/ecosystem')
        self.assertNotIn('ecosystem/projects.json', result.structuredContent['paths'])
        with patch.dict('os.environ', {'ECOSYSTEM_CONTRIBUTIONS_ENABLED': '0'}):
            disabled = Connector(None, None, {}, own_policy=gateway_policy())
        self.assertTrue((await disabled.call({}, POLICY_TOOL, {'project': 'ecosystem'})).isError)

    async def test_request_scope_and_replay(self):
        key = Ed25519PrivateKey.generate()
        check = Verifier(key.public_key(), "mobile")
        owner = actor()

        class Request:
            headers = {"authorization": sign(key, "mobile", owner, b"original")}
            payload = b"original"

            async def body(self):
                return self.payload

        request = Request()
        with self.assertRaises(Denied):
            await Verifier(key.public_key(), "other")(request)
        request.payload = b"modified"
        with self.assertRaises(Denied):
            await check(request)
        request.payload = b"original"
        self.assertEqual(await check(request), owner)
        with self.assertRaises(Denied):
            await check(request)
        with patch("ecosystem.proof.time.time", return_value=1):
            request.headers = {"authorization": sign(key, "mobile", owner, request.payload)}
        with self.assertRaises(Denied):
            await check(request)


class Integration(unittest.TestCase):
    def setUp(self):
        signer = Ed25519PrivateKey.generate()
        self.owner = actor()
        self.seen = []
        self.core_available = True

        async def verify(request):
            auth = request.headers.get("authorization")
            if not auth:
                return None
            if auth != "Bearer test-only":
                raise Denied(403)
            return self.owner

        async def invoke(name, args, principal):
            self.seen.append((name, principal))
            return {"signedIn": principal is not None}

        async def core(request):
            if not self.core_available:
                return httpx.Response(503)
            self.assertEqual(str(request.url), "https://facetoplace.app/mcp")
            if request.headers.get("authorization") == "Bearer test-only":
                self.assertEqual(request.headers.get("x-f2p-secure"), "1")
            data = json.loads(request.content)
            if data["method"] == "tools/list":
                res = {"tools": [{"name": "places", "inputSchema": {"type": "object"}}]}
            else:
                res = {"content": [{"type": "text", "text": "places"}], "isError": False}
            return httpx.Response(200, json={"jsonrpc": "2.0", "id": data["id"], "result": res})

        async def unavailable(request):
            return httpx.Response(503)

        service = project_server("Example MCP", "demo", {
            "list": Tool(Input, "List", public=True), "me": Tool(Input, "Profile"),
            "unapproved": Tool(Input, "Not registered", public=True)
        }, invoke, require_mvse=True, public_key=signer.public_key())
        projects = {name: Project(name, "http://127.0.0.1:" + str(port) + "/mcp", {"list": "public", "me": "mvse"}, frozenset(), host="facetoplace.app")
                    for name, port in (("demo", 35001), ("offline", 35002))}
        projects["facetoplace"] = Project("facetoplace", "https://facetoplace.app/mcp", namespace="", auth="bearer")
        identity = SimpleNamespace(verify=verify)
        adapter = httpx.ASGITransport(app=service)
        upstream = []

        async def intercept(req):
            self.assertNotIn(b"test-only", req.content)
            self.assertNotIn("test-only", str(req.headers))
            self.assertNotIn("cookie", req.headers)
            upstream.append(req)
            return await adapter.handle_async_request(req)

        self.projects = projects
        self.upstream = upstream
        hub = Connector(identity, signer, projects, {
            "facetoplace": httpx.MockTransport(core), "demo": httpx.MockTransport(intercept), "offline": httpx.MockTransport(unavailable)}).app()

        @asynccontextmanager
        async def lifespan(app):
            async with AsyncExitStack() as stack:
                await stack.enter_async_context(service.router.lifespan_context(service))
                await stack.enter_async_context(hub.router.lifespan_context(hub))
                yield
        app = Starlette(routes=hub.routes, lifespan=lifespan)
        self.client = self.enterContext(TestClient(app, base_url="https://facetoplace.app",
            headers={"accept": "application/json, text/event-stream", "x-f2p-secure": "1"}))

    def rpc(self, method, key="", **params):
        req = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        h = {"authorization": "Bearer " + key} if key else {}
        return self.client.post("/eco", headers=h, json=req)

    def test_filtered_discovery_and_direct_calls(self):
        init = self.rpc("initialize", protocolVersion="2025-11-25", capabilities={},
                        clientInfo={"name": "test", "version": "1"})
        self.assertEqual(init.json()["result"]["serverInfo"]["name"], NAME)

        def names(key):
            return {t["name"] for t in self.rpc("tools/list", key).json()["result"]["tools"]}
        self.assertEqual(names("test-only"), {"places", "demo_list", "demo_me"})
        self.assertEqual(names(""), {"places", "demo_list"})
        self.assertEqual(self.rpc("tools/list", "limited").status_code, 403)
        for name, user in (("demo_me", ""), ("demo_unapproved", "test-only"), ("offline_list", "")):
            self.assertTrue(self.rpc("tools/call", user, name=name, arguments={}).json()["result"]["isError"])
        self.assertFalse(self.seen)
        for name in ("places", "demo_me", "demo_list"):
            self.assertFalse(self.rpc("tools/call", "test-only", name=name, arguments={}).json()["result"]["isError"])
        self.assertEqual(self.seen, [("me", self.owner), ("list", None)])
        self.assertTrue(self.upstream)
        self.assertEqual(self.client.post("/mcp", json={}).status_code, 404)

    def test_contributions_are_gateway_owned_and_opt_in(self):
        with patch.dict('os.environ', {'PROJECT_MARKETPLACE_ENABLED': '1'}, clear=True):
            policy = registry()['marketplace'].contributions
        self.projects['demo'] = replace(self.projects['demo'], contributions=policy)
        catalog = self.rpc('tools/list').json()['result']['tools']
        tool, = [item for item in catalog if item['name'] == POLICY_TOOL]
        self.assertEqual(tool['inputSchema']['properties']['project']['enum'], ['demo'])
        self.assertTrue(tool['annotations']['readOnlyHint'])
        for args in ({'project': 'offline'}, {'project': 'demo', 'repository': 'other/repo'}, {}):
            self.assertTrue(self.rpc('tools/call', name=POLICY_TOOL, arguments=args).json()['result']['isError'])
        result = self.rpc('tools/call', name=POLICY_TOOL, arguments={'project': 'demo'}).json()['result']
        self.assertEqual(result['structuredContent'], {'project': 'demo', **policy})
        self.assertFalse(self.seen)
        for invalid in ({'paths': ['../secret.py']}, {'paths': ['**/*.js']}, {'repository': 'https://example.org/repo'},
                        {'guide': 'https://example.org'}, {'checks': ['execute']}, {'repository_id': False}):
            with self.assertRaises(ValueError):
                contribution_policy({**policy, **invalid})

    def test_removing_facetoplace_keeps_other_modules(self):
        self.projects.pop("facetoplace")
        names = {t["name"] for t in self.rpc("tools/list").json()["result"]["tools"]}
        self.assertEqual(names, {"demo_list"})
        self.assertFalse(self.rpc("tools/call", name="demo_list", arguments={}).json()["result"]["isError"])
        self.assertTrue(self.rpc("tools/call", name="places", arguments={}).json()["result"]["isError"])

    def test_facetoplace_failure_does_not_hide_other_modules(self):
        self.core_available = False
        tools = self.rpc("tools/list").json()["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, {"demo_list"})
        self.assertFalse(self.rpc("tools/call", name="demo_list", arguments={}).json()["result"]["isError"])
        self.assertEqual(self.rpc("tools/call", name="places", arguments={}).json()["result"]["structuredContent"],
                         {"error": "FACETOPLACE_UNAVAILABLE"})


class RegistryTests(unittest.TestCase):
    def test_all_projects_in_one_registry(self):
        with patch.dict("os.environ", {}, clear=True):
            projects = registry()
        self.assertEqual(set(projects), {"facetoplace", "unity", "vpnbox"})
        self.assertEqual(projects["facetoplace"].url, "https://facetoplace.app/mcp")
        self.assertEqual(projects["facetoplace"].prefix, "")
        with patch.dict("os.environ", {"PROJECT_FACETOPLACE_ENABLED": "0"}, clear=True):
            self.assertEqual(set(registry()), {"unity", "vpnbox"})
        with patch.dict("os.environ", {"PROJECT_FACETOPLACE_URL": "https://example.org/remote/mcp"}, clear=True):
            self.assertEqual(registry()["facetoplace"].url, "https://example.org/remote/mcp")

    def test_reject_unsafe_operator_endpoints(self):
        for url in ["http://external.example/mcp", "https://user:password@example.org/mcp", "https://example.org/mcp?token=secret"]:
            with patch.dict("os.environ", {"PROJECT_FACETOPLACE_URL": url}, clear=True):
                with self.assertRaises(ValueError):
                    registry()
