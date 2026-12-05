#!/usr/bin/env python3
"""PDF text MCP server backed by poppler's pdftotext.

Read-only. Tools:
  extract_text(path, first_page=1, last_page=0, max_chars=50000)
  search(path, query, max_matches=20, context_chars=160)
  pdf_info(path)

Paths may be absolute, ~-relative, or file:// URLs.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from urllib.parse import unquote, urlparse

import mcp.types as types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

HARD_MAX_CHARS = 200_000
TIMEOUT_SECONDS = 120


def _resolve(raw: str) -> Path:
    text = (raw or "").strip()
    if text.startswith("file://"):
        text = unquote(urlparse(text).path)
    return Path(text).expanduser()


def _run(args: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(
        args, capture_output=True, text=True, timeout=TIMEOUT_SECONDS
    )
    return proc.returncode, proc.stdout, proc.stderr


def _extract(path: Path, first: int, last: int) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"no such file: {path}")
    cmd = ["pdftotext", "-layout", "-f", str(max(1, first))]
    if last and last >= first:
        cmd += ["-l", str(last)]
    cmd += [str(path), "-"]
    code, out, err = _run(cmd)
    if code != 0:
        raise RuntimeError(err.strip() or f"pdftotext exited {code}")
    return out


def _page_count(path: Path) -> int | None:
    try:
        code, out, _ = _run(["pdfinfo", str(path)])
    except (OSError, subprocess.SubprocessError):
        return None
    if code != 0:
        return None
    for line in out.splitlines():
        if line.lower().startswith("pages:"):
            try:
                return int(line.split(":", 1)[1].strip())
            except ValueError:
                return None
    return None


def _schema(**props: dict) -> dict:
    return {
        "type": "object",
        "properties": props,
        "required": [k for k, v in props.items() if v.pop("_required", False)],
    }


def _text(value: str, **extra: object) -> types.TextContent:
    return types.TextContent(type="text", text=value)


SERVER = Server("pdf-text")


@SERVER.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="extract_text",
            description=(
                "Extract laid-out text from a PDF. Returns page-delimited text "
                "and truncates to max_chars."
            ),
            inputSchema=_schema(
                path={"type": "string", "description": "PDF path or file:// URL",
                      "_required": True},
                first_page={"type": "integer", "minimum": 1, "default": 1},
                last_page={"type": "integer", "minimum": 0, "default": 0,
                           "description": "0 or omitted means through the end"},
                max_chars={"type": "integer", "minimum": 1000,
                           "maximum": HARD_MAX_CHARS, "default": 50000},
            ),
        ),
        types.Tool(
            name="search",
            description=(
                "Case-insensitive text search in a PDF. Returns page number "
                "and matching lines."
            ),
            inputSchema=_schema(
                path={"type": "string", "description": "PDF path or file:// URL",
                      "_required": True},
                query={"type": "string", "description": "Text to find",
                       "_required": True},
                max_matches={"type": "integer", "minimum": 1, "maximum": 200,
                             "default": 20},
                context_chars={"type": "integer", "minimum": 40, "maximum": 1000,
                               "default": 160},
            ),
        ),
        types.Tool(
            name="pdf_info",
            description="Return pdfinfo metadata for a PDF, including page count.",
            inputSchema=_schema(
                path={"type": "string", "description": "PDF path or file:// URL",
                      "_required": True},
            ),
        ),
    ]


@SERVER.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.ContentBlock]:
    args = arguments or {}
    try:
        path = _resolve(str(args.get("path", "")))
        if not path.is_file():
            raise FileNotFoundError(f"no such file: {path}")

        if name == "extract_text":
            first = int(args.get("first_page") or 1)
            last = int(args.get("last_page") or 0)
            limit = min(int(args.get("max_chars") or 50000), HARD_MAX_CHARS)
            text = _extract(path, first, last)
            pages = _page_count(path)
            header = f"{path.name}"
            if pages is not None:
                header += f" ({pages} pages)"
            header += f", chars returned {min(len(text), limit)} of {len(text)}\n\n"
            body = text[:limit]
            if len(text) > limit:
                body += f"\n\n[TRUNCATED at {limit} chars; narrow first_page/last_page]"
            return [types.TextContent(type="text", text=header + body)]

        if name == "search":
            query = str(args.get("query", "")).strip()
            if not query:
                raise ValueError("query is required")
            max_matches = max(1, min(int(args.get("max_matches") or 20), 200))
            width = max(40, min(int(args.get("context_chars") or 160), 1000))
            text = _extract(path, 1, 0)
            needle = query.casefold()
            hits: list[str] = []
            for page_no, page in enumerate(text.split("\f"), start=1):
                for line_no, line in enumerate(page.splitlines(), start=1):
                    if needle in line.casefold():
                        trimmed = line.strip()
                        if len(trimmed) > width:
                            trimmed = trimmed[:width] + "..."
                        hits.append(f"p{page_no}:{line_no}: {trimmed}")
                        if len(hits) >= max_matches:
                            break
                if len(hits) >= max_matches:
                    break
            if not hits:
                return [_text(f"No matches for {query!r} in {path.name}")]
            return [_text(f"{len(hits)} match(es) for {query!r} in {path.name}\n"
                          + "\n".join(hits))]

        if name == "pdf_info":
            code, out, err = _run(["pdfinfo", str(path)])
            if code != 0:
                raise RuntimeError(err.strip() or f"pdfinfo exited {code}")
            return [_text(out.strip())]

        raise ValueError(f"unknown tool: {name}")
    except Exception as exc:  # surface the reason to the agent
        return [_text(f"ERROR: {exc}")]


async def main() -> None:
    async with stdio_server() as (read, write):
        await SERVER.run(read, write, SERVER.create_initialization_options())


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
