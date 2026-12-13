#!/usr/bin/env python3
"""Preflight for the Wyrd Star engine and MCP server. Safe to run on your real project: it uses a TEMPORARY session
and a TEMPORARY export folder, and never touches memory/ or your live session file.

  python tools/smoke_test.py

It checks Python, starts the MCP server the way an MCP client does, and runs one read-only call, one mechanical
action, one sealed roll, one export/verification cycle, and the player-role filter. With --desktop-config it also
prints a config snippet with the absolute path for claude_desktop_config.json.

This does NOT test Claude Code itself. For that, follow the first-run check in QUICKSTART.md at the project root.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "mcp_server.py")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    print("%-4s %s%s" % ("PASS" if ok else "FAIL", name, ("  (%s)" % detail) if detail else ""))


class Client:
    def __init__(self, env):
        self.p = subprocess.Popen([sys.executable, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, env=env)
        self.n = 0

    def rpc(self, method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            self.n += 1
            msg["id"] = self.n
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()
        return None if notify else json.loads(self.p.stdout.readline())

    def tool(self, name, args=None):
        r = self.rpc("tools/call", {"name": name, "arguments": args or {}})
        return json.loads(r["result"]["content"][0]["text"])

    def start(self):
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "smoke", "version": "1"}})
        self.rpc("notifications/initialized", notify=True)

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()
            self.p.wait()
        finally:
            for pipe in (self.p.stdout, self.p.stderr):
                if pipe and not pipe.closed:
                    pipe.close()


def main():
    print("Wyrd Star preflight\n" + "-" * 40)
    check("Python 3.8 or newer", sys.version_info >= (3, 8), sys.version.split()[0])
    tmp = tempfile.mkdtemp(prefix="wyrd_smoke_")
    state = os.path.join(tmp, "session.json")
    export_root = os.path.join(tmp, "export")
    env = dict(os.environ, WYRDSTAR_STATE=state, WYRDSTAR_ROLE="gm")
    c = Client(env)
    try:
        c.start()
        tools = c.rpc("tools/list")["result"]["tools"]
        names = {t["name"] for t in tools}
        check("MCP handshake and tool list (41 tools)", len(tools) == 41, "%d tools" % len(tools))
        check("integrity tools present", {"verify_state", "sealed_inspect", "sealed_disclose", "recover_state", "mechanics_export"} <= names)
        r = c.tool("odds", {"pool": 5, "difficulty": 2})
        check("read-only call: odds(5, 2) = 0.4718", r["ok"] and abs(r["result"]["p_success"] - 0.4718) < 1e-9, str(r["result"].get("p_success")))
        r = c.tool("session_new", {"name": "SMOKE TEST", "seed": 1, "party": ["garrick_stone", "kesa_orin"]})
        check("mechanical: session_new", r["ok"])
        r = c.tool("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 2})
        dice = r["result"]["dice"] if r["ok"] else None
        check("mechanical: check (seed 1)", r["ok"] and dice == EXPECTED_DICE, "dice %s (expected %s)" % (dice, EXPECTED_DICE))
        r = c.tool("draw", {"who": "kesa_orin", "size": 1, "circle": 1, "place": "relic", "roll_id": "smoke-1"})
        check("sealed roll recorded immediately", r["ok"] and os.path.exists(os.path.join(tmp, "gm_only", "sealed_ledger.jsonl")))
        r2 = c.tool("draw", {"who": "kesa_orin", "size": 1, "circle": 1, "place": "relic", "roll_id": "smoke-1"})
        check("reroll with the same roll_id is refused", (not r2["ok"]) and "ROLL_ID_EXISTS" in r2["error"])
        r = c.tool("mechanics_export", {"out_root": export_root})
        check("export: saved and verified", r["ok"] and r["result"]["saved"] and r["result"]["verified"], str(r.get("error", ""))[:120])
        r = c.tool("verify_state", {"out_root": export_root})
        check("verify_state: consistent, ledgers intact, snapshots current", r["ok"] and r["result"]["ok"] and r["result"]["snapshots"]["ok"])
        # tamper with a snapshot: verification must notice
        snap = os.path.join(export_root, "memory", "mechanical_state", "PARTY_RESOURCES.md")
        with open(snap, "a", encoding="utf-8") as f:
            f.write("\nhand edit\n")
        r = c.tool("verify_state", {"out_root": export_root})
        check("hand-edited snapshot is detected", r["ok"] and not r["result"]["snapshots"]["ok"])
    except Exception as e:
        check("unexpected error", False, repr(e))
    finally:
        c.close()
    # player role
    env2 = dict(env, WYRDSTAR_ROLE="player")
    p = Client(env2)
    try:
        p.start()
        pn = {t["name"] for t in p.rpc("tools/list")["result"]["tools"]}
        check("player role lists only the 5 player tools", pn == {"session_state", "odds", "note", "verify_state", "marks_report"},
              "%d tools" % len(pn))
        r = p.tool("draw", {"who": "kesa_orin", "size": 1, "circle": 1, "place": "relic", "roll_id": "smoke-2"})
        s = p.tool("session_state", {})
        check("player role refuses rolls; its output has no sealed results",
              not r["ok"] and "GM-only tool" in r.get("error", "") and s["ok"] and "scorpion" not in json.dumps(s))
    except Exception as e:
        check("player role error", False, repr(e))
    finally:
        p.close()
    failed = [r for r in RESULTS if not r[1]]
    print("-" * 40)
    print("%d checks, %d failed" % (len(RESULTS), len(failed)))
    print("\nNote: player-role filtering is OUTPUT filtering. It is not file isolation.")
    if "--desktop-config" in sys.argv:
        print("\nPaste this into claude_desktop_config.json (merge into your existing mcpServers):\n")
        print(json.dumps({"mcpServers": {"wyrdstar": {"command": sys.executable, "args": [SERVER]}}}, indent=2))
    print("\nTemporary files (safe to delete): %s" % tmp)
    return 1 if failed else 0


EXPECTED_DICE = None   # filled below by the self-computation

if __name__ == "__main__":
    # Expected dice for seed 1, Garrick Body 4 + Melee 3 = pool 7 (computed from the engine's own seeded generator)
    sys.path.insert(0, os.path.join(HERE, "..", "engine"))
    from wyrdstar import engine as _E
    _r = _E.RNG(seed=1)
    EXPECTED_DICE = [_r.d10() for _ in range(7)]
    sys.exit(main())
