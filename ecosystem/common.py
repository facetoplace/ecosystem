"""Stateless MCP HTTP transport. Local issuer and gateway routes are fixed by the operator."""
import asyncio
import json
import os
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from mcp import types
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import BaseModel, ConfigDict, Field
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

HOST = "facetoplace.app"
ORIGIN = "https://" + HOST


class Denied(Exception):
    def __init__(self, status, message="FORBIDDEN"):
        self.status = status
        self.message = message


class Principal(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    account: str = Field(pattern=r"^[0-9a-f]{24}$")
    binding: str = Field(pattern=r"^[0-9a-f]{64}$")
    sub: str | None = Field(pattern=r"^[0-9a-f]{24}$")
    manage: bool
    agent: bool


class Identity:
    def __init__(self, transport=None):
        self.secret = Path(os.environ.get("IDENTITY_KEY") or os.environ["F2P_PRINCIPAL_KEY"]).read_text().strip()
        if len(self.secret) < 32:
            raise ValueError("Invalid issuer configuration")
        self.base = "http://127.0.0.1:" + str(int(os.getenv("FACE_PORT", "18741")))
        self.url = os.getenv("IDENTITY_URL", self.base + "/internal/mcp/principal")
        self.token_prefix = os.getenv("IDENTITY_TOKEN_PREFIX", "f2p_mcp_")
        self.transport = transport

    async def verify(self, request):
        auth = request.headers.get("authorization")
        if auth is None:
            return None
        if request.headers.get("x-f2p-secure") != "1":
            raise Denied(426, "USE_HTTPS_PORT_8443")
        if len(auth) > 180 or not auth.startswith("Bearer " + self.token_prefix):
            raise Denied(401, "INVALID_TOKEN")
        try:
            async with httpx.AsyncClient(transport=self.transport, timeout=4, trust_env=False) as client:
                reply = await client.post(self.url,
                                          headers={"authorization": auth, "x-service-key": self.secret})
            if reply.status_code == 401:
                raise Denied(401, "INVALID_TOKEN")
            if reply.status_code == 403:
                raise Denied(403, "ECOSYSTEM_KEY_REQUIRED")
            reply.raise_for_status()
            return Principal.model_validate_json(reply.content)
        except (httpx.HTTPError, ValueError):
            raise Denied(503, "IDENTITY_UNAVAILABLE") from None


class Limits:
    def __init__(self):
        self.windows = OrderedDict()

    def allow(self, key, maximum):
        now = time.monotonic()
        start, count = self.windows.pop(key, (now, 0))
        if now - start >= 60:
            start, count = now, 0
        self.windows[key] = start, count + 1
        if len(self.windows) > 20000:
            self.windows.popitem(last=False)
        return count < maximum


def failure(message):
    return types.CallToolResult(isError=True, content=[types.TextContent(type="text", text=message)],
                                structuredContent={"error": message})


def response(status, message):
    return JSONResponse({"error": message}, status, headers={"cache-control": "private, no-store"})


def application(server, path, authorize, extra=()):
    sessions = StreamableHTTPSessionManager(
        server, stateless=True, json_response=True,
        security_settings=TransportSecuritySettings(allowed_hosts=[HOST], allowed_origins=[ORIGIN]))
    limits = Limits()

    @asynccontextmanager
    async def lifespan(app):
        async with sessions.run():
            yield

    class Endpoint:
        async def __call__(self, scope, receive, send):
            req = Request(scope, receive)
            h = req.headers
            try:
                if h.get("host") != HOST or h.get("origin", ORIGIN) != ORIGIN:
                    raise Denied(403)
                if req.method != "POST":
                    raise Denied(405, "METHOD_NOT_ALLOWED")
                if h.get("content-type", "").split(";")[0].strip().lower() != "application/json":
                    raise Denied(415, "JSON_REQUIRED")
                size = h.get("content-length", "")
                if len(size) > 6 or not size.isdigit() or int(size) > 65536:
                    raise Denied(413, "BODY_TOO_LARGE")
                peer = h.get("x-f2p-peer", "local")
                if not limits.allow(peer, 180) or not limits.allow(None, 1800):
                    raise Denied(429, "RATE_LIMITED")
                body = await req.body()
                if len(body) != int(size):
                    raise Denied(400, "INVALID_REQUEST")
                scope["actor"] = await authorize(req)
            except Denied as error:
                return await response(error.status, error.message)(scope, receive, send)

            async def replay():
                nonlocal body
                if body is None:
                    return await receive()
                data, body = body, None
                return {"type": "http.request", "body": data, "more_body": False}

            await sessions.handle_request(scope, replay, send)

    return Starlette(routes=[Route(path, Endpoint()), *extra], lifespan=lifespan)
