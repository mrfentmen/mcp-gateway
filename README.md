# MCP Gateway

Aggregates the user's MCP servers (stdio) and exposes them over **Streamable HTTP**
on `127.0.0.1:8931/mcp`. One generic client talks to every server behind it.

```console
mcp_call.py  --->  http://127.0.0.1:8931/mcp  --->  gateway.py  --stdio-->  node dist/index.js (x68) / pyvenv servers (x4) / npm servers (x5)
  (client)              (Streamable HTTP)              (aggregates,
                                                       prefixes tools)
```

**Scale (verified 2026-09-14): 95 backends, 361 tools.** All 75 keyless repos
from the builder's MCP catalog are wired (setlist.fm needs an API key and is
excluded; adobe-premiere/gimp need desktop apps; meilisearch/opensearch need
their own servers), plus 10 more of the builder's own keyless servers found in
a later audit (wikidata, wayback, unicode, unicode-security, vgmdb, vg-resource,
wikisource, worktree-orbit, tides, yugioh), plus official MCP servers: filesystem, memory (knowledge
graph), sequential-thinking, everything (reference), Context7, shell, fetch,
time, sqlite.

## Files

- `gateway.py` — the proxy. Reads `backends.json`, spawns each backend over
  stdio, re-exports tools as `<prefix>__<tool>`.
- `mcp_call.py` — generic client: `mcp_call.py list`, `mcp_call.py call <tool> '<json>'`.
- `backends.json` — `{"port": 8931, "backends": [{"prefix": ..., "command": ..., "args": [...]}]}`.
  Add a server here and restart the gateway. Optional per-backend `"env"` merges
  over the gateway's child env.
- `start-gateway.sh` — starts the gateway. Run after every VM reboot (reboots
  kill it; nothing survives).
- `.venv/` — Python env with `mcp<2`.

## Skills

68 skills, one per wired backend:

- `~/workspace/skills//SKILL.md`mcp-8bitpeoples
- `~/workspace/skills//SKILL.md`mcp-aitomogotchi
- `~/workspace/skills//SKILL.md`mcp-animefiller
- `~/workspace/skills//SKILL.md`mcp-archive-org
- `~/workspace/skills//SKILL.md`mcp-artifactgauge
- `~/workspace/skills//SKILL.md`mcp-audius
- `~/workspace/skills//SKILL.md`mcp-brainrot
- `~/workspace/skills//SKILL.md`mcp-buildcache
- `~/workspace/skills//SKILL.md`mcp-cisa-kev
- `~/workspace/skills//SKILL.md`mcp-codepet
- `~/workspace/skills//SKILL.md`mcp-commoncrawl
- `~/workspace/skills//SKILL.md`mcp-configweather
- `~/workspace/skills//SKILL.md`mcp-contractdiff
- `~/workspace/skills//SKILL.md`mcp-dependencylicensechange
- `~/workspace/skills//SKILL.md`mcp-deprecation-radar
- `~/workspace/skills//SKILL.md`mcp-dnd5e
- `~/workspace/skills//SKILL.md`mcp-dwarffortress
- `~/workspace/skills//SKILL.md`mcp-envcontract
- `~/workspace/skills//SKILL.md`mcp-evidencediff
- `~/workspace/skills//SKILL.md`mcp-federal-register
- `~/workspace/skills//SKILL.md`mcp-flakyhistory
- `~/workspace/skills//SKILL.md`mcp-fourchan
- `~/workspace/skills//SKILL.md`mcp-gamebanana
- `~/workspace/skills//SKILL.md`mcp-gbif
- `~/workspace/skills//SKILL.md`mcp-gitreflogarchaeologist
- `~/workspace/skills//SKILL.md`mcp-gopher
- `~/workspace/skills//SKILL.md`mcp-gw2
- `~/workspace/skills//SKILL.md`mcp-hiddenpalace
- `~/workspace/skills//SKILL.md`mcp-ietf
- `~/workspace/skills//SKILL.md`mcp-incident-timeline
- `~/workspace/skills//SKILL.md`mcp-jisho
- `~/workspace/skills//SKILL.md`mcp-licenseboundary
- `~/workspace/skills//SKILL.md`mcp-lichess
- `~/workspace/skills//SKILL.md`mcp-lockstep
- `~/workspace/skills//SKILL.md`mcp-mangadex
- `~/workspace/skills//SKILL.md`mcp-migrationmap
- `~/workspace/skills//SKILL.md`mcp-modrinth
- `~/workspace/skills//SKILL.md`mcp-musicbrainz
- `~/workspace/skills//SKILL.md`mcp-nyc311
- `~/workspace/skills//SKILL.md`mcp-open-library
- `~/workspace/skills//SKILL.md`mcp-openalex
- `~/workspace/skills//SKILL.md`mcp-openapi-scout
- `~/workspace/skills//SKILL.md`mcp-openfoodfacts
- `~/workspace/skills//SKILL.md`mcp-osrs
- `~/workspace/skills//SKILL.md`mcp-osv
- `~/workspace/skills//SKILL.md`mcp-pokemontcg
- `~/workspace/skills//SKILL.md`mcp-policetransparency
- `~/workspace/skills//SKILL.md`mcp-radiobrowser
- `~/workspace/skills//SKILL.md`mcp-release-notes-forge
- `~/workspace/skills//SKILL.md`mcp-repo-forensics
- `~/workspace/skills//SKILL.md`mcp-rom
- `~/workspace/skills//SKILL.md`mcp-runtimesupport
- `~/workspace/skills//SKILL.md`mcp-schemacompatibility
- `~/workspace/skills//SKILL.md`mcp-schemasieve
- `~/workspace/skills//SKILL.md`mcp-screenplaywriter
- `~/workspace/skills//SKILL.md`mcp-scryfall
- `~/workspace/skills//SKILL.md`mcp-secret-hygiene
- `~/workspace/skills//SKILL.md`mcp-segaretro
- `~/workspace/skills//SKILL.md`mcp-shebangsherpa
- `~/workspace/skills//SKILL.md`mcp-smogon
- `~/workspace/skills//SKILL.md`mcp-spaceweather
- `~/workspace/skills//SKILL.md`mcp-spdx
- `~/workspace/skills//SKILL.md`mcp-speedrun
- `~/workspace/skills//SKILL.md`mcp-steam
- `~/workspace/skills//SKILL.md`mcp-telnetbbs
- `~/workspace/skills//SKILL.md`mcp-testshape
- `~/workspace/skills//SKILL.md`mcp-tetriswiki
- `~/workspace/skills//SKILL.md`mcp-textfiles

## Sandbox gotchas (learned the hard way)

1. **The MCP SDK's stdio spawner strips the environment.** `get_default_environment()`
   only inherits `HOME, LOGNAME, PATH, SHELL, TERM, USER` on Linux. Proxy vars,
   `NODE_USE_ENV_PROXY`, and `NODE_EXTRA_CA_CERTS` must be passed explicitly via
   `StdioServerParameters(env=...)` — `gateway.py` does this via `CHILD_ENV`.
2. **Background spawns get a DIFFERENT egress proxy credential than the
   foreground shell** (same length, different value). Never hardcode the
   foreground's proxy URL — `start-gateway.sh` intentionally exports nothing
   and lets the background native env flow through.
3. **Egress does TLS interception.** Node's bundled CA store rejects it
   (`self-signed certificate in certificate chain`); the sandbox provides
   `NODE_EXTRA_CA_CERTS=/run/hatch/egress-tls/ca-bundle.pem` for exactly this.
   It must be in the child's env (see #1).
4. **httpx trips over the sandbox proxy vars** (bracketed IPv6 in `no_proxy`
   breaks its URL parsing). `mcp_call.py` uses `trust_env=False` since the
   gateway is localhost-only.
