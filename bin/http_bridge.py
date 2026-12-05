#!/usr/bin/env python3
"""Stdio bridge to a remote Streamable HTTP MCP server.

The gateway spawns stdio backends only. Some of the servers in the config are
remote endpoints (grep.app, GitHub's MCP, Kaggle); this turns one of those into
a stdio server the gateway can spawn:

    python bin/http_bridge.py https://mcp.grep.app
    python bin/http_bridge.py https://www.kaggle.com/mcp '{"Authorization":"Bearer …"}'

Tools are listed once at startup and calls are forwarded unchanged. The optional
second argument is a JSON object of request headers, which is how bearer-token
endpoints (Kaggle) authenticate.

Headers are attached to the httpx client, not passed to the transport: the
modern `streamable_http_client` takes a pre-built client and has no `headers`
parameter, and the deprecated `streamablehttp_client(..., headers=)` shim drops
them, which made Kaggle answer "Unauthenticated" despite a valid token.

If the remote endpoint requires OAuth, initialization fails here and the
gateway logs the backend as down rather than dying.
"""
import asyncio
import json
import sys
from typing import Any

import httpx
import mcp.types as types
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server


class _NoCookieClient(httpx.AsyncClient):
    """Keep Set-Cookie out of the session.

    Kaggle's MCP hands back an anonymous session cookie during `initialize` and
    then resolves identity from that cookie, ignoring the bearer token, so every
    tool call answers "Unauthenticated" despite a valid token on the wire.
    Dropping the cookie leaves the Authorization header as the only identity.
    """

    async def send(self, request: httpx.Request, **kwargs: Any) -> httpx.Response:
        response = await super().send(request, **kwargs)
        if self.cookies:
            self.cookies.clear()
        return response


async def main(url: str, headers: dict[str, str] | None = None) -> None:
    timeout = httpx.Timeout(30.0, read=300.0)
    async with _NoCookieClient(headers=headers or None, timeout=timeout,
                               follow_redirects=True) as client:
        async with streamable_http_client(url, http_client=client) as (read, write, _):
            async with ClientSession(read, write) as remote:
                await remote.initialize()
                tools = (await remote.list_tools()).tools
                print(f"http-bridge: {len(tools)} tools from {url}", file=sys.stderr, flush=True)

                server = Server("http-bridge")

                @server.list_tools()
                async def _list_tools() -> list[types.Tool]:
                    return tools

                @server.call_tool()
                async def _call_tool(name: str, arguments: dict[str, Any]) -> list[types.ContentBlock]:
                    result = await remote.call_tool(name, arguments or {})
                    return result.content

                async with stdio_server() as (sread, swrite):
                    await server.run(sread, swrite, server.create_initialization_options())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: http_bridge.py <streamable-http-url> [headers-json]")
    hdrs = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    asyncio.run(main(sys.argv[1], hdrs))
