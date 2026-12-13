#!/usr/bin/env python3
"""Tool-use bridge. Reads one tool call as JSON ({"name": ..., "input": {...}}) from stdin or argv[1]
and prints the engine's JSON response. Use this as the executor behind tools/tool_definitions.json.

Environment:
  WYRDSTAR_STATE   path to the session file (default: state/session.json)
  WYRDSTAR_SEED    seed for stateless rolls (default 1)
  WYRDSTAR_ROLE    'gm' (default), 'player' or 'analyst' (WYRDSTAR_ARCHIVE_ROOT; read-only, archived runs). Player role allows only S.PLAYER_TOOLS and strips GM-only blocks from results.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
from wyrdstar import session as S  # noqa: E402


def run(call: dict) -> dict:
    if os.environ.get("WYRDSTAR_ROLE", "gm") == "analyst":   # read-only, archived runs only (CHG-076)
        return S.analyst_call(call["name"], call.get("input", {}), os.environ.get("WYRDSTAR_ARCHIVE_ROOT", ""))
    if os.environ.get("WYRDSTAR_ROLE", "gm") == "player":
        refusal = S.player_refusal(call["name"], call.get("input", {}))
        if refusal:
            return refusal
    out = S.call(call["name"], call.get("input", {}),
                 state_path=os.environ.get("WYRDSTAR_STATE", S.DEFAULT_STATE),
                 seed=int(os.environ.get("WYRDSTAR_SEED", "1")))
    if os.environ.get("WYRDSTAR_ROLE", "gm") == "player":
        out = S.player_safe(out)
    return out


if __name__ == "__main__":
    raw = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    print(json.dumps(run(json.loads(raw)), ensure_ascii=False))
