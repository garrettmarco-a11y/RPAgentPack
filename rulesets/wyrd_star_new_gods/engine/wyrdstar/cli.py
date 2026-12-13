"""Command line: python -m wyrdstar call <tool> '<json args>' [--state PATH] [--seed N]
                 python -m wyrdstar tools
                 python -m wyrdstar odds <pool> <difficulty>
Prints one JSON object. Pass --player-safe to strip GM-only blocks."""
import argparse
import json
import sys

from . import session as S


def main(argv=None):
    p = argparse.ArgumentParser(prog="wyrdstar")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("call")
    c.add_argument("tool")
    c.add_argument("args", nargs="?", default="{}")
    c.add_argument("--state", default=S.DEFAULT_STATE)
    c.add_argument("--seed", type=int, default=1)
    c.add_argument("--player-safe", action="store_true")
    sub.add_parser("tools")
    o = sub.add_parser("odds")
    o.add_argument("pool", type=int)
    o.add_argument("difficulty", type=int)
    a = p.parse_args(argv)
    if a.cmd == "tools":
        print(json.dumps(sorted(S.TOOLS), indent=1))
        return 0
    if a.cmd == "odds":
        print(json.dumps(S.call("odds", {"pool": a.pool, "difficulty": a.difficulty}), indent=1))
        return 0
    try:
        args = json.loads(a.args)
    except json.JSONDecodeError as e:
        print(json.dumps({"ok": False, "error": "Arguments must be valid JSON: %s" % e}))
        return 2
    out = S.call(a.tool, args, state_path=a.state, seed=a.seed)
    if a.player_safe:
        out = S.player_safe(out)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
