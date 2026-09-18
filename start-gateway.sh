#!/bin/bash
# Starts the MCP gateway.
# The sandbox provides working proxy/TLS env vars natively to background
# processes; this script intentionally does NOT overwrite them. (An earlier
# version hardcoded the foreground shell's proxy URL, but background spawns
# get a *different* egress credential - overwriting broke TLS.)
# gateway.py passes the proxy/TLS vars through to MCP server children
# explicitly because the MCP SDK's stdio spawner strips them.
set -u
cd "$HOME/workspace/mcp-gateway"
exec .venv/bin/python gateway.py
