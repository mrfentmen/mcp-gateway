# MCP Gateway

One local MCP endpoint in front of **32 MCP servers and 330 tools**. Agents
connect to `http://127.0.0.1:8931/mcp/` once instead of each spawning and
holding its own copy of every server.

```text
agent  --->  http://127.0.0.1:8931/mcp/  --->  gateway.py  --stdio-->  32 backends
             (one Streamable HTTP URL)          (lazy, prefixed)        (node, python, npx, uvx, remote)
```

## Why

Running five agents (OpenCode, Codex, Vibe, Hermes, Freebuff) with overlapping
MCP configs means the same servers get spawned several times each and the
machine runs out of memory. Here a backend process exists only while one of its
tools is being called:

- **Lazy start** — nothing is spawned at boot. The catalog is served from
  `tools-cache.json`, so every client sees every tool immediately.
- **Idle stop** — a backend is shut down after `MCP_GATEWAY_IDLE_SECONDS`
  (default 300) without a call.
- **Namespacing** — tools are re-exported as `<backend>__<tool>`
  (`fs__read_file`, `duckdb__query`, `rust_analyzer__rust_analyzer_hover`), so
  two servers can both have a `search` tool without colliding.
- **One credential file** — `.env` holds tokens; `backends.json` only names
  them via `envFrom`, and each value is passed only to the backend that asks
  for it.

Full tool list: [`TOOLS.md`](TOOLS.md) (human-readable) and
[`tools-cache.json`](tools-cache.json) (names, descriptions and JSON schemas).

## Quick start

macOS or Linux, Python 3.10+ and Node 20+:

```bash
git clone https://github.com/mrfentmen/mcp-gateway.git
cd mcp-gateway

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

(cd servers && npm install)     # node-based backends
cp .env.example .env            # fill in the tokens you actually use

./start-gateway.sh
```

The gateway prints:

```text
gateway: 32 backends configured, 330 tools cached; lazy start, idle stop after 300s
gateway: serving Streamable HTTP on 127.0.0.1:8931/mcp
```

Then point any MCP client at `http://127.0.0.1:8931/mcp/` (keep the trailing
slash — Starlette answers a POST to `/mcp` with a 307 the MCP client will not
follow).

After editing `backends.json`, rebuild the catalog once so clients see the new
tools without starting the backend:

```bash
.venv/bin/python gateway.py --refresh
```

That spawns every backend in turn (concurrency 3) and updates
`tools-cache.json`. Backends that fail are logged and skipped; the rest are
still cached.

## Client setup

Any Streamable HTTP MCP client works. The exact shape per client:

**OpenCode** (`~/.config/opencode/opencode.jsonc`):

```jsonc
{
  "mcp": {
    "gateway": { "type": "remote", "url": "http://127.0.0.1:8931/mcp/" }
  }
}
```

**Codex** (`~/.codex/config.toml`):

```toml
[mcp_servers.gateway]
url = "http://127.0.0.1:8931/mcp/"
enabled = true
```

**Vibe** (`~/.vibe/config.toml`):

```toml
[[mcp_servers]]
name = "gateway"
url = "http://127.0.0.1:8931/mcp/"
transport = "streamable-http"
```

**Hermes** (`~/.hermes/config.yaml`):

```yaml
mcp_servers:
  gateway:
    url: http://127.0.0.1:8931/mcp/
    enabled: true
```

**Claude Desktop / Cursor / Freebuff** (`mcpServers` object):

```json
{
  "mcpServers": {
    "gateway": { "type": "http", "url": "http://127.0.0.1:8931/mcp/" }
  }
}
```

Once the gateway is wired, remove the individual server entries from each
agent's config — otherwise every agent keeps its own copy of what the gateway
already provides. Reconnect instructions after a gateway restart:

| Client | Without losing the current session |
| --- | --- |
| OpenCode | `POST /api/location/reload` on its local API, or `/reload` in the TUI |
| Codex | `codex resume --last` in a new process |
| Vibe | `vibe --continue` |
| Hermes | self-probes failed servers every 300s; otherwise `hermes mcp test gateway` |
| Freebuff | restart the app (config is read at startup) |

## `backends.json`

```json
{
  "port": 8931,
  "backends": [
    {
      "prefix": "fs",
      "command": "${GATEWAY_HOME}/servers/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js",
      "args": ["${HOME}/Desktop"]
    },
    {
      "prefix": "duckdb",
      "command": "uvx",
      "args": ["--with", "mcp<2", "mcp-server-duckdb", "--db-path", "${GATEWAY_HOME}/duckdb.duckdb", "--readonly"]
    },
    {
      "prefix": "github_pat",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "envFrom": ["GITHUB_PERSONAL_ACCESS_TOKEN"]
    },
    {
      "prefix": "grep",
      "url": "https://mcp.grep.app"
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `prefix` | Tool namespace. Required, must be unique. |
| `command` / `args` | Stdio server to spawn. `${VAR}` expands from the environment, including `HOME` and `GATEWAY_HOME` (set to this checkout automatically). |
| `url` | Remote Streamable HTTP server. Spawned through `bin/http_bridge.py`, which turns it into a stdio server. |
| `headers` | Optional HTTP headers for `url` backends. Values may use `${VAR}`; a header whose variable is unset is dropped. |
| `env` | Extra environment for the child process. |
| `envFrom` | Names copied from the gateway's environment (populated by `.env`). |

`${VAR}` expansion keeps the config portable. Repo-local code is referenced as
`${GATEWAY_HOME}/servers/...`, so a clone runs from any directory. Paths that
point into a personal tree (`${HOME}/Desktop/neuron-surgery`, the `fs` root,
the `mcp_terminal` workdir allowlist) are still yours to edit.

Backends marked `"$comment"` in `backends.json` need a machine-specific setting
or a third-party install — see the inventory below.

## Backends

330 tools across 30 contributing backends. `github` and `mcp_advisor` are
configured but expose 0 tools.

| Backend | Tools | Source |
| --- | ---: | --- |
| `pharos` | 37 | `npx pharos-mcp` — LSP-style symbol/reference/memory tooling |
| `cratesio` | 29 | remote `cratesio-mcp.fly.dev` |
| `lsp_server` | 29 | `npx lsp-mcp-server` — diagnostics, symbols, rename, workspace |
| `git_full` | 28 | `npx @cyanheads/git-mcp-server` |
| `github_pat` | 26 | `npx @modelcontextprotocol/server-github` + PAT |
| `code_index` | 25 | `code-index-mcp serve` — repo index, callers/callees, git history |
| `playwright` | 25 | `@playwright/mcp --headless` |
| `fs` | 14 | official filesystem server, root `${HOME}/Desktop` |
| `mcp_terminal` | 13 | `@mako10k/mcp-shell-server` — persistent shell + terminals |
| `screenplaywriter` | 12 | `npx screenplaywriter-mcp@1.0.3` — Fountain read/write/analyze |
| `rust_analyzer` | 11 | Rust Analyzer, one workspace at a time via `set_workspace` |
| `memory` | 9 | official knowledge-graph server, `memory.json` |
| `ast_grep_official` | 7 | `ast-grep-mcp` — structural search/rewrite |
| `semgrep_local` | 7 | `servers/node_modules/mcp-server-semgrep` — SAST with rule sets |
| `analysis` | 6 | this repo: `servers/python/analysis_mcp.py` |
| `sqlite` | 6 | `uvx --with mcp<2 mcp-server-sqlite` |
| `time` | 6 | `time-mcp` |
| `weavatrix_git` | 6 | `weavatrix-git` — repo snapshots and worktree safety |
| `rebut` | 5 | `rebut mcp` — adversarial review |
| `secstack` | 5 | this repo: `servers/python/secstack_mcp.py` — nuclei, httpx, ffuf, raw fetch |
| `docs_rs` | 4 | `@nuskey8/docs-rs-mcp` |
| `node_repl` | 4 | ChatGPT desktop app's node REPL |
| `pdf` | 3 | this repo: `servers/pdf_text_mcp.py` over `pdftotext` |
| `research` | 3 | this repo: `servers/python/research_mcp.py` |
| `websearch` | 3 | `uvx duckduckgo-mcp-server` |
| `context7` | 2 | `@upstash/context7-mcp` — library docs |
| `fetch` | 2 | `fetch-mcp` — URL fetch and YouTube transcripts |
| `duckdb` | 1 | `uvx --with mcp<2 mcp-server-duckdb`, read-only |
| `grep` | 1 | remote `mcp.grep.app` — GitHub code search |
| `think` | 1 | official sequential-thinking server |
| `github` | 0 | remote `api.githubcopilot.com` — returns 401 here; use `github_pat` |
| `mcp_advisor` | 0 | `mcp-advisor`; starts but lists nothing |

### Backends that need an external install

The Python servers (`research`, `analysis`, `secstack`, `pdf`) are vendored in
`servers/python/`, and `screenplaywriter` comes from npm. These four still need
something already on the machine, because their code is not redistributable
here:

| Backend | Needs |
| --- | --- |
| `code_index` | `code-index-mcp` on `PATH` (Homebrew) |
| `rebut` | `~/.local/node/bin/rebut` |
| `rust_analyzer` | `rust-analyzer-mcp` from `cargo install` |
| `node_repl` | the ChatGPT desktop app's bundled REPL |

The gateway starts backends lazily, so a missing one costs nothing until a tool
from it is called. Delete the entry if you don't have the tool.

## Gotchas

1. **The MCP SDK's stdio spawner strips the environment.** Only `HOME`, `PATH`,
   `SHELL`, `TERM`, `USER` and similar survive. Proxy variables and
   `NODE_EXTRA_CA_CERTS` must be passed explicitly — `gateway.py` does this with
   `PROXY_ENV_KEYS` / `CHILD_ENV`.
2. **Pin `mcp<2`.** MCP SDK 2.x removed `Server.list_resources`, which several
   downstream servers still call; under 2.x, DuckDB and SQLite crash on startup.
   Both are launched with `uvx --with mcp<2`.
3. **Remote servers may need OAuth.** `bin/http_bridge.py` forwards static
   headers but does not implement an OAuth flow, so a remote that demands OAuth
   fails at initialize and shows up as 0 tools.
4. **`--refresh` is not needed to serve.** The running gateway serves the cached
   catalog and updates the cache whenever a backend starts, so a warm backend's
   tools appear even if the file was stale. Run `--refresh` after editing
   `backends.json` so clients see new tools before the first call.
5. **Startup cost is paid on first call.** A cold backend can take up to
   `MCP_GATEWAY_START_TIMEOUT` (default 60s) to answer its first tool call.
6. **Playwright runs headless** (`--headless`) because the gateway has no display
   context; drop the flag if you want visible windows.
7. **`mcp_terminal` runs real shell commands.** `MCP_SHELL_SECURITY_MODE` is
   `permissive` on this machine (the `restrictive` mode needs Linux + bubblewrap).
   The workdir allowlist in `backends.json` is machine-specific — review it
   before enabling the backend for an agent.

## Security

- The server binds `127.0.0.1` only. Do not expose it to a network without
  putting authentication in front of it: every tool behind it is callable.
- `.env` is git-ignored. `backends.json` contains names only (`envFrom`), never
  token values.
- `github_pat` needs a classic PAT with `repo` scope; the gateway passes it only
  to that backend.
- Be aware of what you wire up: `fs` reads and writes under its root,
  `mcp_terminal` executes commands, `git_full` can push, `secstack` can scan
  hosts. Scope them to what the agents actually need.

## Files

| File | Purpose |
| --- | --- |
| `gateway.py` | The proxy: lazy backend manager, tool namespacing, Streamable HTTP server, `--refresh`. |
| `mcp_call.py` | CLI client: `mcp_call.py list`, `mcp_call.py call <tool> '<json>'`. |
| `backends.json` | Backend definitions. |
| `tools-cache.json` | Cached tool names/descriptions/schemas — what `tools/list` is served from. |
| `TOOLS.md` | Readable catalog generated from the cache. |
| `bin/http_bridge.py` | Wraps a remote Streamable HTTP server as a stdio backend. |
| `servers/pdf_text_mcp.py` | PDF text extraction (`pdftotext`) exposed as `pdf__extract_text`, `pdf__search`, `pdf__pdf_info`. |
| `servers/python/` | Vendored Python backends: `research_mcp.py` (+ `market_research.py`), `analysis_mcp.py`, `secstack_mcp.py`, and their shared `mcp_lib.py`. |
| `start-gateway.sh` | Sources `.env` and runs the gateway in the foreground. |
| `start-detached.py` | Double-fork launcher so the gateway survives the spawning terminal. |
| `requirements.txt` | Python deps, with `mcp<2` pinned. |

## License

MIT — see [LICENSE](LICENSE).
