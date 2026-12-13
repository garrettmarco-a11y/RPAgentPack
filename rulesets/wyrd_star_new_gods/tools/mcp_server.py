#!/usr/bin/env python3
"""Minimal MCP server (stdio, JSON-RPC 2.0, newline-delimited) exposing the Wyrd Star engine as tools.

Pure standard library, no installation needed beyond Python 3.8+. Use it from Claude Desktop or Claude Code.

Environment:
  WYRDSTAR_STATE   session file path (default: <project>/memory/mechanical_state/session.json, found by walking up
                   from this file to the folder containing ACTIVE_CAMPAIGN.md or CORE_RULES.md)
  WYRDSTAR_ROLE    'gm' (default) or 'player'. 'player' hides the GM-only tools and strips sealed results from responses.
                   This is OUTPUT FILTERING only. A process that can read memory/gm_only/ can still read the sealed ledger.
                   Real isolation needs separate sessions and scoped file permissions.
                   'analyst' (CHG-076) lists only verify_state, session_state, marks_report and sealed_inspect, each
                   with a required run id; it reads archived runs under WYRDSTAR_ARCHIVE_ROOT, read-only, with no lock.
  WYRDSTAR_ARCHIVE_ROOT  analyst role only: the project's archive/runs folder
  WYRDSTAR_SEED    seed for stateless rolls (default 1)

Claude Desktop (claude_desktop_config.json):
  {"mcpServers": {"wyrdstar": {"command": "python", "args": ["/ABSOLUTE/PATH/rulesets/wyrd_star_new_gods/tools/mcp_server.py"]}}}
Claude Code:
  claude mcp add wyrdstar -- python /ABSOLUTE/PATH/rulesets/wyrd_star_new_gods/tools/mcp_server.py
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
from wyrdstar import session as S  # noqa: E402

SUPPORTED = ["2025-06-18", "2025-03-26", "2024-11-05"]
ROLE = os.environ.get("WYRDSTAR_ROLE", "gm")
SEED = int(os.environ.get("WYRDSTAR_SEED", "1"))

with open(os.path.join(ROOT, "tools", "tool_definitions.json"), encoding="utf-8") as _f:
    DEFS = json.load(_f)
GM_ONLY_TOOLS = S.GM_ONLY_TOOLS   # a player-role server lists only S.PLAYER_TOOLS and refuses the rest (NOT file isolation)
TOOLS = [{"name": d["name"], "description": d["description"], "inputSchema": d["input_schema"]}
         for d in DEFS if not (ROLE == "player" and d["name"] in GM_ONLY_TOOLS)]
ARCHIVE_ROOT = os.environ.get("WYRDSTAR_ARCHIVE_ROOT", "")
if ROLE == "analyst":   # four read-only tools, each on an archived run named by a required run id (CHG-076)
    TOOLS = []
    for d in DEFS:
        if d["name"] in S.ANALYST_TOOLS:
            schema = json.loads(json.dumps(d["input_schema"]))
            schema.setdefault("properties", {}).pop("out_root", None)
            schema["properties"]["run"] = {"type": "string", "description": "Run id of an archived run under archive/runs/, for example R01."}
            schema["required"] = sorted(set(schema.get("required", [])) | {"run"})
            TOOLS.append({"name": d["name"], "inputSchema": schema,
                          "description": "ANALYST (read-only, archived run): " + d["description"] +
                                         (" In the analyst role it also checks the run's MANIFEST.sha256 (archive_manifest)." if d["name"] == "verify_state" else "")})


def reply(msg_id, result=None, error=None):
    out = {"jsonrpc": "2.0", "id": msg_id}
    if error is not None:
        out["error"] = error
    else:
        out["result"] = result
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(msg):
    method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
    if method == "initialize":
        want = params.get("protocolVersion")
        reply(mid, {"protocolVersion": want if want in SUPPORTED else SUPPORTED[-1],
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "wyrdstar-engine", "version": S.ENGINE_VERSION},
                    "instructions": "Wyrd Star rules engine. Every roll, harm, reserve change and clock tick goes through these tools. "
                                    "Never invent a roll. Results marked gm_only must not be shown to players."})
    elif method == "ping":
        reply(mid, {})
    elif method == "tools/list":
        reply(mid, {"tools": TOOLS})
    elif method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        if ROLE == "analyst":
            res = S.analyst_call(name, args, ARCHIVE_ROOT)
            reply(mid, {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}], "isError": not res.get("ok", False)})
            return
        refusal = S.player_refusal(name, args) if ROLE == "player" else None
        if refusal:
            reply(mid, {"content": [{"type": "text", "text": json.dumps(refusal)}], "isError": True})
            return
        res = S.call(name, args, state_path=S.DEFAULT_STATE, seed=SEED)
        if ROLE == "player":
            res = S.player_safe(res)
        reply(mid, {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}], "isError": not res.get("ok", False)})
    elif method in ("resources/list",):
        reply(mid, {"resources": []})
    elif method in ("prompts/list",):
        reply(mid, {"prompts": []})
    elif mid is not None:                       # unknown request: JSON-RPC method not found
        reply(mid, error={"code": -32601, "message": "Method not found: %s" % method})
    # notifications (no id), including notifications/initialized: no response


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            reply(None, error={"code": -32700, "message": "Parse error"})
            continue
        try:
            handle(msg)
        except Exception as e:                  # never crash the transport
            if msg.get("id") is not None:
                reply(msg["id"], error={"code": -32603, "message": "Internal error: %s" % e})


if __name__ == "__main__":
    main()
