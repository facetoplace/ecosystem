"""Reusable transport for a project MCP. Tool implementations live in the owning projects."""
import asyncio
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

import httpx
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from mcp import types
from mcp.server.lowlevel import Server
from pydantic import BaseModel, ConfigDict, ValidationError

from .common import application, failure
from .proof import Verifier


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class Problem(Exception):
    pass


@dataclass(frozen=True)
class Tool:
    schema: type[Input]
    description: str
    write: bool = False
    public: bool = False

    def definition(self, name):
        return types.Tool(name=name, description=self.description, inputSchema=self.schema.model_json_schema(),
                          outputSchema={"type": "object"}, annotations=types.ToolAnnotations(
                              readOnlyHint=not self.write, destructiveHint=self.write, openWorldHint=True,
                              idempotentHint=name != "connect"))


async def fetch(client, path, data, service):
    try:
        async with client:
            async with client.stream("POST", path, json=data) as res:
                if res.is_redirect:
                    raise Problem(service + "_UNAVAILABLE")
                raw = bytearray()
                async for chunk in res.aiter_bytes():
                    if len(raw) + len(chunk) > 512000:
                        raise Problem(service + "_UNAVAILABLE")
                    raw.extend(chunk)
                result = json.loads(raw)
                if not isinstance(result, dict):
                    raise ValueError()
                if res.status_code != 200 or "error" in result:
                    code = result.get("error", "")
                    if isinstance(code, str) and re.fullmatch("[a-z_]{3,48}", code):
                        raise Problem(service + "_" + code.upper())
                    raise Problem(service + "_UNAVAILABLE")
                return result
    except (httpx.HTTPError, ValueError, OSError):
        raise Problem(service + "_UNAVAILABLE") from None


def project_server(name, audience, tools, invoke, *, require_mvse, extra=(), public_key=None):
    if public_key is None:
        public_key = load_pem_public_key(Path(os.environ["DELEGATION_PUBLIC_KEY"]).read_bytes())
    server = Server(name, version="1.0.0")
    concurrency = asyncio.Semaphore(6)

    def allowed(op, actor):
        return op.public or bool(actor and actor.manage and (not require_mvse or actor.sub))

    @server.list_tools()
    async def list_tools():
        actor = server.request_context.request.scope["actor"]
        return [tool.definition(key) for key, tool in tools.items() if allowed(tool, actor)]

    @server.call_tool(validate_input=False)
    async def call_tool(name, arguments):
        actor = server.request_context.request.scope["actor"]
        op = tools.get(name)
        if not op:
            return failure("UNKNOWN_TOOL")
        if not allowed(op, actor):
            return failure("FORBIDDEN" if actor else "AUTH_REQUIRED")
        if concurrency.locked():
            return failure("RATE_LIMITED")
        try:
            args = op.schema.model_validate(arguments).model_dump(exclude_none=True)
            async with concurrency, asyncio.timeout(24):
                return await invoke(name, args, None if op.public else actor)
        except ValidationError:
            return failure("INVALID_ARGUMENTS")
        except Problem as exc:
            return failure(str(exc))
        except Exception:
            return failure(audience.upper() + "_UNAVAILABLE")

    return application(server, "/mcp", Verifier(public_key, audience), extra)
