#!/bin/bash
# Starts the MCP gateway from wherever this checkout lives.
# gateway.py reads backends.json next to itself and exposes the aggregated
# tools at http://127.0.0.1:8931/mcp/
#
# Credentials live in .env (git-ignored) and are exported here; backends.json
# only names them through "envFrom".
set -u
cd "$(dirname "${BASH_SOURCE[0]}")"
if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi
exec .venv/bin/python gateway.py
