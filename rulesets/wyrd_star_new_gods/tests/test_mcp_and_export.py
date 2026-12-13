import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

RULESET = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text, mode="w"):
    with open(path, mode, encoding="utf-8") as f:
        f.write(text)


class McpClient:
    def __init__(self, project, role="gm"):
        env = dict(os.environ, WYRDSTAR_ROLE=role)
        env.pop("WYRDSTAR_STATE", None)
        script = os.path.join(project, "rulesets", "wyrd_star_new_gods", "tools", "mcp_server.py")
        self.p = subprocess.Popen([sys.executable, script], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, env=env)
        self.n = 0

    def send(self, method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            self.n += 1
            msg["id"] = self.n
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()
        if notify:
            return None
        return json.loads(self.p.stdout.readline())

    def tool(self, name, args=None):
        r = self.send("tools/call", {"name": name, "arguments": args or {}})
        return r["result"], json.loads(r["result"]["content"][0]["text"])

    def close(self):
        """Close every pipe so no file handle is left open (avoids ResourceWarning)."""
        self.p.stdin.close()
        self.p.wait(timeout=5)
        self.p.stdout.close()
        self.p.stderr.close()


class TestMcpAndExport(unittest.TestCase):
    def setUp(self):
        self.project = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.project, "rulesets"))
        shutil.copytree(RULESET, os.path.join(self.project, "rulesets", "wyrd_star_new_gods"),
                        ignore=shutil.ignore_patterns("__pycache__", "*.json.bak"))
        write_text(os.path.join(self.project, "ACTIVE_CAMPAIGN.md"), "# stub\n")

    def test_handshake_and_tool_list(self):
        c = McpClient(self.project)
        r = c.send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
        self.assertEqual(r["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(r["result"]["serverInfo"]["version"], "0.28-playtest")
        self.assertIn("tools", r["result"]["capabilities"])
        c.send("notifications/initialized", notify=True)
        r = c.send("tools/list")
        names = {t["name"] for t in r["result"]["tools"]}
        self.assertEqual(len(names), 41)
        self.assertTrue({"attack", "cast", "draw", "scorpion", "mechanics_export", "session_new", "verify_state", "sealed_inspect", "sealed_disclose", "recover_state",
                         "contest", "advance", "add_combatant", "clear_bonus", "end_exchange",
                         "belief_call", "marks_report", "scene_checkpoint"} <= names)
        for t in r["result"]["tools"]:
            self.assertEqual(t["inputSchema"]["type"], "object")
        r = c.send("no/such/method")
        self.assertEqual(r["error"]["code"], -32601)
        c.close()

    def test_play_and_export_in_project_layout(self):
        c = McpClient(self.project)
        c.send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
        raw, out = c.tool("session_new", {"seed": 9, "party": ["tobin_vale", "garrick_stone"],
                                           "foes": [{"id": "g", "name": "Guardian", "template": "T1 veteran", "type": "Construct"}]})
        self.assertFalse(raw["isError"])
        # state file must land in the project's memory/mechanical_state/
        self.assertTrue(os.path.exists(os.path.join(self.project, "memory", "mechanical_state", "session.json")))
        raw, out = c.tool("draw", {"who": "tobin_vale", "size": 1, "circle": 1, "place": "relic"})
        self.assertIn("scorpion", out["result"])                         # GM sees it
        c.tool("attack", {"attacker": "garrick_stone", "target": "g", "weapon": "sword"})
        raw, out = c.tool("mechanics_export")
        self.assertTrue(out["ok"], out)
        ms = os.path.join(self.project, "memory", "mechanical_state")
        go = os.path.join(self.project, "memory", "gm_only")
        for f in ("CHARACTER_MECHANICS.md", "PARTY_RESOURCES.md", "EFFECTS_AND_CONDITIONS.md", "WORLD_MECHANICS.md", "ROLL_LEDGER.md"):
            self.assertTrue(os.path.exists(os.path.join(ms, f)), f)
        for f in ("FOES_STATE.md", "SEALED_ROLLS.md"):
            self.assertTrue(os.path.exists(os.path.join(go, f)), f)
        ledger = read_text(os.path.join(ms, "ROLL_LEDGER.md"))
        sheet = read_text(os.path.join(ms, "CHARACTER_MECHANICS.md"))
        sealed = read_text(os.path.join(go, "SEALED_ROLLS.md"))
        self.assertIn("Tobin Vale", sheet)
        self.assertNotIn("Guardian", sheet)                               # foe stats stay out of the shared folder
        self.assertNotIn("Tier", ledger)                                  # the scorpion result is not in the public ledger
        self.assertIn("sealed", ledger.lower())
        self.assertIn("Sealed roll 1", sealed)
        c.close()

    def test_player_role_cannot_see_scorpion(self):
        gm = McpClient(self.project, role="gm")
        gm.send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
        gm.tool("session_new", {"seed": 2, "party": ["kesa_orin"]})
        gm.close()
        pl = McpClient(self.project, role="player")
        pl.send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
        names = {t["name"] for t in pl.send("tools/list")["result"]["tools"]}
        for hidden in ("scorpion", "sealed_inspect", "sealed_disclose", "add_combatant"):
            self.assertNotIn(hidden, names)
        self.assertEqual(names, {"session_state", "odds", "note", "verify_state", "marks_report"})   # CHG-064
        raw, out = pl.tool("add_combatant", {"spec": {"id": "x", "name": "X", "template": "T1 mook"}})
        self.assertTrue(raw["isError"])
        raw, out = pl.tool("draw", {"who": "kesa_orin", "size": 1, "circle": 1, "place": "relic"})
        self.assertTrue(raw["isError"])                                       # the GM makes every roll (CHG-064)
        raw, out = pl.tool("session_state", {})
        self.assertFalse(raw["isError"])
        self.assertNotIn("scorpion", json.dumps(out))
        raw, out = pl.tool("scorpion", {"circle": 1, "place": "relic"})
        self.assertTrue(raw["isError"])
        pl.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
