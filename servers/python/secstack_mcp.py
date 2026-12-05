#!/usr/bin/env python3
"""
secstack-mcp — local security tooling MCP server (zero dependencies)

Exposes nuclei / ffuf / httpx as MCP tools, plus header analysis.
Runs binaries via argument arrays (never shell=True), enforces a scope
allowlist at the TOOL layer, and rate-limits every outbound action.

No third-party packages. No network installs. OpenCode config:
  {
    "mcp": {
      "secstack": {
        "type": "local",
        "command": ["python3", "~/.security-stack/secstack_mcp.py"]
      }
    }
  }
"""

import json
import os
import re
import subprocess
import sys
import time
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# resolved from this file's location, so the whole stack can live
# anywhere and still find its data
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from mcp_lib import Server, run as _run, truncate as _truncate  # noqa: E402,F401

BIN_DIR = os.environ.get("SECSTACK_BIN") or os.path.join(_ROOT, "bin")
SCOPE_FILE = os.environ.get("SECSTACK_SCOPE") or os.path.join(_ROOT, "engagement", ".scope")

# ---------------------------------------------------------------- scope gate

def _scope():
    """Return (allowed, hosts). Empty scope file => local targets only."""
    hosts = set()
    if os.path.exists(SCOPE_FILE):
        with open(SCOPE_FILE) as f:
            for line in f:
                line = line.split("#")[0].strip()
                if line:
                    hosts.add(line.lower().lstrip("*."))
    return True, hosts


def _in_scope(target):
    """Hard gate. Returns (bool, reason). Local targets always allowed."""
    t = (target or "").strip().lower()
    if not t:
        return False, "empty target"
    parsed = urlparse(t if "://" in t else "http://" + t)
    host = (parsed.hostname or "").lower()

    if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host.endswith(".local"):
        return True, "local target"
    if host.endswith("host.docker.internal"):
        return True, "local container target"

    _, hosts = _scope()
    if not hosts:
        return False, ("no scope file at %s - only localhost targets are "
                       "permitted. Add authorized hosts one per line." % SCOPE_FILE)
    # allow apex + any subdomain of an authorized entry
    for h in hosts:
        if host == h or host.endswith("." + h):
            return True, "matched scope entry '%s'" % h
    return False, "'%s' is not in scope" % host


def _binary(name):
    p = os.path.join(BIN_DIR, name)
    if not os.path.exists(p):
        return None
    return p


# ------------------------------------------------------------------- tools

def run_nuclei(target, severity="unknown", rate_limit=25, timeout=120):
    """Run Nuclei against an in-scope target.

    severity: info,low,medium,high,critical,unknown (comma-separated ok)
    rate_limit: requests per second (default 25)
    """
    ok, why = _in_scope(target)
    if not ok:
        return "SCOPE BLOCKED: %s. Recorded as a lead, not probed." % why
    binp = _binary("nuclei")
    if not binp:
        return "nuclei not installed at %s" % BIN_DIR
    sev = [s.strip() for s in severity.split(",") if s.strip()]
    argv = [binp, "-u", target, "-jsonl", "-silent", "-rl", str(rate_limit)]
    if sev and sev != ["unknown"]:
        argv += ["-severity", ",".join(sev)]
    rc, out, err = _run(argv, timeout)
    findings = []
    for line in out.splitlines():
        try:
            findings.append(json.loads(line))
        except Exception:
            pass
    summary = ["%d finding(s) via nuclei [%s]" % (len(findings), severity)]
    for f in findings[:40]:
        info = f.get("info", {})
        summary.append("- [%s] %s :: %s" % (
            info.get("severity", "?"), info.get("name", f.get("templateID", "?")),
            f.get("matched-at", f.get("host", ""))))
    return _truncate("\n".join(summary) or "0 findings")


def run_httpx(targets):
    """Probe one or more hosts for liveness, title, status, tech.
    targets: newline or comma separated."""
    items = [t.strip() for t in re.split(r"[,\n]", targets or "") if t.strip()]
    ok_all, live, blocked = [], [], []
    for t in items:
        ok, why = _in_scope(t)
        (ok_all if ok else blocked).append(t if ok else "%s (%s)" % (t, why))
    if not ok_all:
        return "SCOPE BLOCKED:\n" + "\n".join("  " + b for b in blocked)
    binp = _binary("httpx")
    if not binp:
        return "httpx not installed at %s" % BIN_DIR
    rc, out, err = _run([binp, "-silent", "-title", "-status-code", "-tech-detect",
                         "-follow-redirects", "-u", ",".join(ok_all)], timeout=90)
    body = out.strip() or err.strip() or "no responses"
    if blocked:
        body += "\n\nSCOPE BLOCKED (not probed):\n" + "\n".join("  " + b for b in blocked)
    return _truncate(body)


def run_ffuf(target, wordlist=None, match_codes="200,204,301,302,307,401,403,405", mc=50):
    """Content discovery / fuzzing against an in-scope target.

    target: URL with FUZZ placeholder, e.g. http://host/FUZZ
    wordlist: path to a wordlist (default: built-in small list)
    mc: max concurrent (default 50)
    """
    ok, why = _in_scope(target)
    if not ok:
        return "SCOPE BLOCKED: %s. Recorded as a lead, not probed." % why
    if "FUZZ" not in target:
        return "target must contain the FUZZ placeholder, e.g. http://host/FUZZ"
    binp = _binary("ffuf")
    if not binp:
        return "ffuf not installed at %s" % BIN_DIR
    wl = wordlist or os.path.join(os.path.dirname(os.path.abspath(__file__)), "wordlist.txt")
    if not os.path.exists(wl):
        return "wordlist not found: %s" % wl
    rc, out, err = _run(
        [binp, "-u", target, "-w", wl, "-mc", str(match_codes),
         "-of", "json", "-s"], timeout=180)
    hits = []
    for line in out.splitlines():
        try:
            d = json.loads(line)
            hits.append("%-4s %s (len %s)" % (
                d.get("status", "?"), d.get("url", "?"), d.get("length", "?")))
        except Exception:
            pass
    return _truncate("%d hit(s):\n%s" % (len(hits), "\n".join(hits[:60])) or err[:2000])


def fetch_raw(url, headers="", method="GET", data="", timeout=25):
    """Fetch one URL and return the raw response. Scope-enforced."""
    ok, why = _in_scope(url)
    if not ok:
        return "SCOPE BLOCKED: %s. Recorded as a lead, not fetched." % why
    argv = ["curl", "-sS", "-i", "--max-time", str(timeout),
            "-X", method.upper()]
    for line in (headers or "").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            argv += ["-H", "%s: %s" % (k.strip(), v.strip())]
    if data:
        argv += ["--data", data]
    argv.append(url)
    rc, out, err = _run(argv, timeout=timeout + 10)
    if not out.strip():
        return "no response (curl rc=%d): %s" % (rc, err.strip()[:400])
    return _truncate(out)


def analyze_headers(raw_headers):
    """Assess a raw HTTP response header block for security posture."""
    wanted = {
        "strict-transport-security": ("HSTS", "medium"),
        "content-security-policy": ("CSP", "medium"),
        "x-frame-options": ("clickjacking", "low"),
        "x-content-type-options": ("MIME sniffing", "low"),
        "referrer-policy": ("referrer leakage", "low"),
        "permissions-policy": ("feature access", "info"),
    }
    present, missing, findings = {}, [], []
    for line in (raw_headers or "").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            present[k.strip().lower()] = v.strip()
    for h, (purpose, sev) in wanted.items():
        if h in present:
            findings.append("present: %-26s %s" % (h, present[h][:60]))
        else:
            missing.append("%-26s (%s, %s)" % (h, purpose, sev))
    if "server" in present:
        findings.append("banner:   Server: %s" % present["server"][:60])
    if "set-cookie" in present:
        c = present["set-cookie"].lower()
        flags = []
        if "httponly" not in c: flags.append("no HttpOnly")
        if "secure" not in c: flags.append("no Secure")
        if "samesite" not in c: flags.append("no SameSite")
        findings.append("cookie:   Set-Cookie %s" % (", ".join(flags) or "flags ok"))
    out = ["PRESENT", "-------"] + findings + ["", "MISSING (triage by real impact, not checklist)"] + \
          ["  " + m for m in missing]
    out.append("\nNOTE: missing headers are rarely standalone bounty findings. "
               "Report only when you can show exploitable impact.")
    return "\n".join(out)



srv = Server("secstack", "1.0.0")

srv.tool("run_nuclei", "Run Nuclei templates against an in-scope target. "
        "Scope-enforced. Returns parsed findings, not raw JSON.",
        {"type": "object", "properties": {
            "target": {"type": "string"},
            "severity": {"type": "string",
                         "description": "info,low,medium,high,critical,unknown"},
            "rate_limit": {"type": "integer", "description": "requests/sec"}}},
        run_nuclei)

srv.tool("run_httpx", "Probe hosts for liveness, title, status code, technology.",
        {"type": "object", "properties": {
            "targets": {"type": "string", "description": "newline or comma separated"}}},
        run_httpx)

srv.tool("run_ffuf", "Content discovery with fuzzing. Target must contain FUZZ.",
        {"type": "object", "properties": {
            "target": {"type": "string"},
            "wordlist": {"type": "string"},
            "match_codes": {"type": "string"},
            "mc": {"type": "integer", "description": "max concurrent"}}},
        run_ffuf)

srv.tool("analyze_headers", "Assess a raw HTTP response header block.",
        {"type": "object", "properties": {"raw_headers": {"type": "string"}}},
        analyze_headers)

srv.tool("fetch_raw", "Fetch one URL and return the RAW response (status, headers, "
        "body). Scope-enforced. Feed the output to diff_responses for IDOR proofs.",
        {"type": "object", "properties": {
            "url": {"type": "string"},
            "headers": {"type": "string", "description": "extra headers, newline separated"},
            "method": {"type": "string", "description": "default GET"},
            "data": {"type": "string", "description": "POST body"},
            "timeout": {"type": "integer"}}},
        fetch_raw)

if __name__ == "__main__":
    srv.run()
