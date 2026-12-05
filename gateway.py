#!/usr/bin/env python3
"""MCP gateway: aggregates stdio MCP servers and exposes them over Streamable HTTP.

Config: backends.json next to this file:
  {"port": 8931, "backends": [{"prefix": "openlibrary", "command": "node",
    "args": ["/path/to/dist/index.js"]}, ...]}

Downstream tools appear as <prefix>__<tool>, e.g. openlibrary__search_books.
Serves Streamable HTTP at http://127.0.0.1:<port>/mcp

Backends are lazy: nothing is spawned until a tool is called, and an idle
backend is stopped again after MCP_GATEWAY_IDLE_SECONDS (default 300). The
tools/list response comes from tools-cache.json, so clients see every tool
without paying for every process. Rebuild that cache with:

    .venv/bin/python gateway.py --refresh
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import os
import re
import sys
import time
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path

import mcp.types as types
from mcp import StdioServerParameters
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.applications import Starlette
from starlette.routing import Mount

HERE = Path(__file__).resolve().parent
# backends.json names repo-local files as ${GATEWAY_HOME}/servers/... so a clone
# works from any directory; callers can still override it with a real env var.
os.environ.setdefault("GATEWAY_HOME", str(HERE))
CFG_PATH = HERE / "backends.json"
CACHE_PATH = HERE / "tools-cache.json"
CFG = json.loads(CFG_PATH.read_text())

START_TIMEOUT = float(os.environ.get("MCP_GATEWAY_START_TIMEOUT", "60"))
IDLE_SECONDS = float(os.environ.get("MCP_GATEWAY_IDLE_SECONDS", "300"))
REFRESH_CONCURRENCY = int(os.environ.get("MCP_GATEWAY_REFRESH_CONCURRENCY", "3"))
REAP_EVERY = 15.0


# The MCP SDK's stdio client only inherits a tiny allowlist of env vars
# (HOME, PATH, ...), so proxy settings must be passed explicitly or the
# downstream servers' fetch() calls fail. Merged over the SDK defaults.
PROXY_ENV_KEYS = ("https_proxy", "http_proxy", "HTTPS_PROXY", "HTTP_PROXY",
                  "ALL_PROXY", "all_proxy", "NODE_USE_ENV_PROXY",
                  "no_proxy", "NO_PROXY",
                  # Egress proxy does TLS interception; node needs its CA.
                  "NODE_EXTRA_CA_CERTS")
CHILD_ENV = {k: v for k in PROXY_ENV_KEYS if (v := os.environ.get(k))}


_VAR_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def _expand(value: str) -> str:
    """Expand ${VAR} in paths, args and env values.

    Keeps backends.json portable: entries name ${HOME}/... instead of one
    machine's absolute paths. An unset variable is left as-is rather than
    emptied, so a missing value shows up as an obviously wrong path in the
    backend's error instead of silently pointing at "/".
    """
    return _VAR_RE.sub(lambda m: os.environ.get(m.group(1), m.group(0)), value)


def _expand_headers(raw: dict | None) -> dict:
    """Header values may reference env vars as ${NAME}, so tokens stay in .env.

    A header whose variable is unset is dropped rather than sent empty.
    """
    out = {}
    for name, value in (raw or {}).items():
        expanded = re.sub(
            r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}",
            lambda m: os.environ.get(m.group(1)) or m.group(0),
            value,
        )
        if expanded and "${" not in expanded:
            out[name] = expanded
    return out


def _env_for(backend: dict) -> dict:
    """Env for one backend: its explicit values plus names pulled from ours.

    `envFrom` keeps credentials out of backends.json: the name is listed there,
    the value comes from the gateway's environment (start-gateway.sh sources the
    git-ignored .env). A name with no value is simply skipped.
    """
    env = {k: _expand(v) if isinstance(v, str) else v
           for k, v in (backend.get("env") or {}).items()}
    for name in backend.get("envFrom") or []:
        if (value := os.environ.get(name)):
            env[name] = value
    return env


def _tool_schema(tool: types.Tool) -> dict:
    return {
        "name": tool.name,
        "description": tool.description or "",
        "inputSchema": tool.inputSchema or {"type": "object"},
    }


def _cached_tool(entry: dict) -> types.Tool:
    return types.Tool(
        name=entry.get("name", ""),
        description=entry.get("description") or None,
        inputSchema=entry.get("inputSchema") or {"type": "object"},
    )


def _load_cache() -> dict[str, list[dict]]:
    try:
        raw = json.loads(CACHE_PATH.read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(raw, dict):
        return {}
    return {k: v for k, v in raw.items() if isinstance(v, list)}


def _save_cache(cache: dict[str, list[dict]]) -> None:
    tmp = CACHE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cache, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, CACHE_PATH)


class Backend:
    """One downstream MCP server, running only while it is being used."""

    def __init__(self, cfg: dict, cache: dict, cache_lock: asyncio.Lock):
        self.cfg = cfg
        self.prefix = cfg["prefix"]
        self.cache = cache
        self.cache_lock = cache_lock
        self.live_tools: list[types.Tool] = []
        self.session: ClientSession | None = None
        self._task: asyncio.Task | None = None
        self._ready = False
        self._ready_evt = asyncio.Event()
        self._error: BaseException | None = None
        self._queue: asyncio.Queue = asyncio.Queue()
        self._lock = asyncio.Lock()
        self._last_used = time.monotonic()
        self._inflight = 0

    def _params(self) -> StdioServerParameters:
        b = self.cfg
        command, args = b.get("command"), list(b.get("args") or [])
        if b.get("url"):
            command = str(HERE / ".venv/bin/python")
            args = [str(HERE / "bin/http_bridge.py"), b["url"]]
            if headers := _expand_headers(b.get("headers")):
                args.append(json.dumps(headers))
        if not command:
            raise ValueError(f"backend '{self.prefix}' has no command or url")
        return StdioServerParameters(
            command=_expand(command),
            args=[_expand(a) if isinstance(a, str) else a for a in args],
            env={**CHILD_ENV, **_env_for(b)},
        )

    async def _run(self) -> None:
        try:
            async with stdio_client(self._params()) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = (await session.list_tools()).tools
                    self.live_tools = tools
                    async with self.cache_lock:
                        self.cache[self.prefix] = [_tool_schema(t) for t in tools]
                        _save_cache(self.cache)
                    self.session = session
                    self._ready = True
                    self._ready_evt.set()
                    print(f"gateway: backend '{self.prefix}' up, "
                          f"{len(tools)} tools", flush=True)
                    while True:
                        item = await self._queue.get()
                        if item is None:
                            break
                        fut, name, args = item
                        try:
                            fut.set_result(await session.call_tool(name, args))
                        except BaseException as exc:
                            if not fut.done():
                                fut.set_exception(exc)
                            raise
                        finally:
                            self._inflight -= 1
        except asyncio.CancelledError:
            pass
        except BaseException as exc:  # anyio wraps the real error
            self._error = exc
            print(f"gateway: backend '{self.prefix}' stopped: {exc}",
                  flush=True)
        finally:
            self.session = None
            self._ready = False
            self._inflight = 0
            self._ready_evt.set()
            self._fail_pending(
                self._error or RuntimeError(f"{self.prefix}: backend stopped"))

    def _fail_pending(self, exc: BaseException) -> None:
        while True:
            try:
                item = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                return
            if item is None:
                continue
            fut = item[0]
            if not fut.done():
                fut.set_exception(exc)

    async def start(self) -> None:
        async with self._lock:
            if self._task is not None and not self._task.done() and self._ready:
                return
            if self._task is None or self._task.done():
                self._error = None
                self._ready = False
                self._ready_evt.clear()
                self._task = asyncio.create_task(
                    self._run(), name=f"mcp-backend-{self.prefix}")
            try:
                await asyncio.wait_for(self._ready_evt.wait(), START_TIMEOUT)
            except asyncio.TimeoutError as exc:
                await self._shutdown()
                raise RuntimeError(
                    f"{self.prefix}: did not start within {START_TIMEOUT:g}s") from exc
            if self._error is not None:
                await self._shutdown()
                raise RuntimeError(f"{self.prefix}: {self._error}")

    async def _shutdown(self) -> None:
        task = self._task
        if task is not None and not task.done():
            await self._queue.put(None)
            try:
                await asyncio.wait_for(task, 10)
            except (asyncio.TimeoutError, asyncio.CancelledError):
                task.cancel()
                with contextlib.suppress(BaseException):
                    await task
        self._task = None
        self.session = None
        self._ready = False
        self._inflight = 0

    async def stop(self) -> None:
        async with self._lock:
            await self._shutdown()

    async def call(self, name: str, args: dict) -> types.CallToolResult:
        await self.start()
        self._inflight += 1
        self._last_used = time.monotonic()
        fut: asyncio.Future = asyncio.get_running_loop().create_future()
        await self._queue.put((fut, name, args))
        try:
            return await fut
        finally:
            self._last_used = time.monotonic()

    def idle_seconds(self) -> float:
        if not self._ready or self._inflight:
            return 0.0
        return time.monotonic() - self._last_used


async def _reaper(backends: dict[str, Backend]) -> None:
    while True:
        await asyncio.sleep(REAP_EVERY)
        for be in list(backends.values()):
            if be.idle_seconds() > IDLE_SECONDS:
                print(f"gateway: backend '{be.prefix}' idle, stopping", flush=True)
                await be.stop()


async def refresh() -> None:
    cache = _load_cache()
    lock = asyncio.Lock()
    sem = asyncio.Semaphore(REFRESH_CONCURRENCY)

    async def one(cfg: dict) -> bool:
        async with sem:
            be = Backend(cfg, cache, lock)
            try:
                await be.start()
                print(f"refresh: {be.prefix}: {len(be.live_tools)} tools",
                      flush=True)
                return True
            except BaseException as exc:
                print(f"refresh: {be.prefix}: FAILED: {exc}", flush=True)
                return False
            finally:
                await be.stop()

    results = await asyncio.gather(*(one(b) for b in CFG["backends"]))
    print(f"refresh: {sum(results)}/{len(results)} backends cached "
          f"in {CACHE_PATH}", flush=True)


async def serve() -> None:
    cache = _load_cache()
    cache_lock = asyncio.Lock()
    backends: dict[str, Backend] = {}
    for b in CFG["backends"]:
        prefix = b.get("prefix")
        if not prefix:
            continue
        if prefix in backends:
            print(f"gateway: duplicate prefix '{prefix}', keeping first",
                  flush=True)
            continue
        backends[prefix] = Backend(b, cache, cache_lock)

    gateway = Server("mcp-gateway")

    @gateway.list_tools()
    async def _list_tools() -> list[types.Tool]:
        out: list[types.Tool] = []
        for prefix, be in backends.items():
            if be._ready:
                out.extend(types.Tool(
                    name=f"{prefix}__{t.name}",
                    description=f"[{prefix}] {t.description or ''}".strip(),
                    inputSchema=t.inputSchema,
                ) for t in be.live_tools)
            else:
                out.extend(types.Tool(
                    name=f"{prefix}__{entry['name']}",
                    description=f"[{prefix}] {entry.get('description') or ''}".strip(),
                    inputSchema=entry.get("inputSchema") or {"type": "object"},
                ) for entry in cache.get(prefix, []) if entry.get("name"))
        return out

    @gateway.call_tool()
    async def _call_tool(name: str, arguments: dict) -> list[types.ContentBlock]:
        prefix, _, tool_name = name.partition("__")
        be = backends.get(prefix)
        if not be or not tool_name:
            raise ValueError(f"unknown tool: {name}")
        result = await be.call(tool_name, arguments or {})
        return result.content

    session_manager = StreamableHTTPSessionManager(app=gateway, stateless=True)

    @asynccontextmanager
    async def lifespan(app: Starlette):
        reaper_task = asyncio.create_task(_reaper(backends), name="mcp-reaper")
        try:
            async with session_manager.run():
                yield
        finally:
            reaper_task.cancel()
            with contextlib.suppress(BaseException):
                await reaper_task
            await asyncio.gather(*(be.stop() for be in backends.values()),
                                 return_exceptions=True)

    async def handle_mcp(scope, receive, send):
        await session_manager.handle_request(scope, receive, send)

    starlette_app = Starlette(
        lifespan=lifespan,
        routes=[Mount("/mcp", app=handle_mcp)],
    )

    import uvicorn
    port = int(os.environ.get("MCP_GATEWAY_PORT", CFG.get("port", 8931)))
    cached = sum(len(v) for v in cache.values())
    print(f"gateway: {len(backends)} backends configured, {cached} tools cached; "
          f"lazy start, idle stop after {IDLE_SECONDS:g}s", flush=True)
    print(f"gateway: serving Streamable HTTP on 127.0.0.1:{port}/mcp",
          flush=True)
    config = uvicorn.Config(starlette_app, host="127.0.0.1", port=port,
                            log_level="warning")
    await uvicorn.Server(config).serve()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true",
                        help="spawn every backend once and rebuild tools-cache.json")
    args = parser.parse_args()
    try:
        asyncio.run(refresh() if args.refresh else serve())
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
