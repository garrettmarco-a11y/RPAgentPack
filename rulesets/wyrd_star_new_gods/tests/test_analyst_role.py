"""CHG-076: the analyst role reads an archived run (archive/runs/<run>/), read-only and lock-free, with four tools, and
verify_state checks the run's MANIFEST.sha256."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from wyrdstar import session as S         # noqa: E402


def snapshot(folder):
    out = {}
    for d, _, names in os.walk(folder):
        for n in names:
            p = os.path.join(d, n)
            with open(p, "rb") as f:
                out[os.path.relpath(p, folder)] = f.read()
    return out


class TestAnalystRole(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        live = os.path.join(cls.tmp, "project")
        os.makedirs(os.path.join(live, "memory", "mechanical_state"))
        os.makedirs(os.path.join(live, "memory", "gm_only"))
        with open(os.path.join(live, "CORE_RULES.md"), "w", encoding="utf-8") as f:
            f.write("# stub\n")
        st = os.path.join(live, "memory", "mechanical_state", "session.json")
        for tool, args in (("session_new", {"name": "run", "seed": 9, "party": ["wren_tallow", "garrick_stone"]}),
                           ("check", {"who": "wren_tallow", "attribute": "Mind", "ability": "Awareness", "difficulty": 2}),
                           ("sealed_choice", {"roll_id": "r-init", "options": ["a", "b", "c"]}),
                           ("mechanics_export", {})):
            r = S.call(tool, args, state_path=st)
            assert r["ok"], r
        cls.archive = os.path.join(cls.tmp, "archive", "runs")
        cls.master = os.path.join(cls.tmp, "master_R01")
        os.makedirs(cls.master)
        shutil.copytree(os.path.join(live, "memory"), os.path.join(cls.master, "memory"))
        with open(os.path.join(cls.master, "TRANSCRIPT.md"), "w", encoding="utf-8") as f:
            f.write("S1-1 beat 1: GM narrates.\n")
        S.write_manifest(cls.master)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        shutil.rmtree(self.archive, ignore_errors=True)
        os.makedirs(self.archive)
        self.run_dir = os.path.join(self.archive, "R01")
        shutil.copytree(self.master, self.run_dir)

    def a(self, tool, args):
        return S.analyst_call(tool, args, self.archive)

    def test_four_tools_work_and_write_nothing(self):
        before = snapshot(self.archive)
        v = self.a("verify_state", {"run": "R01"})
        self.assertTrue(v["ok"], v)
        self.assertTrue(v["result"]["ok"])
        self.assertTrue(v["result"]["archive_manifest"]["ok"])
        self.assertTrue(v["result"]["snapshots"]["ok"])
        self.assertTrue(self.a("session_state", {"run": "R01"})["ok"])
        self.assertTrue(self.a("marks_report", {"run": "R01"})["ok"])
        si = self.a("sealed_inspect", {"run": "R01", "ref": "r-init"})
        self.assertTrue(si["ok"])
        self.assertEqual(si["result"]["count"], 1)
        self.assertEqual(snapshot(self.archive), before)            # byte-identical: no lock file, no writes

    def test_other_tools_refused(self):
        before = snapshot(self.archive)
        for tool in ("check", "session_new", "mechanics_export", "note", "recover_state", "odds", "sealed_disclose"):
            r = self.a(tool, {"run": "R01"})
            self.assertFalse(r["ok"], tool)
            self.assertIn("Not an analyst tool", r["error"])
        self.assertEqual(snapshot(self.archive), before)
        self.assertFalse(S.call_readonly("check", {}, os.path.join(self.run_dir, "memory", "mechanical_state", "session.json"))["ok"])

    def test_bad_run_ids_refused(self):
        os.makedirs(os.path.join(self.tmp, "archive", "outside", "memory", "mechanical_state"), exist_ok=True)
        for run in ("", "..", "../outside", "R01/../R01", "/R01", "R01\\x", "R99", "C:"):
            r = self.a("verify_state", {"run": run})
            self.assertFalse(r["ok"], run)
        self.assertFalse(S.analyst_call("verify_state", {"run": "R01"}, "")["ok"])
        self.assertIn("out_root", self.a("verify_state", {"run": "R01", "out_root": self.tmp})["error"])

    def test_manifest_detects_tamper_addition_and_absence(self):
        led = os.path.join(self.run_dir, "TRANSCRIPT.md")
        with open(led, "a", encoding="utf-8") as f:
            f.write("an edit\n")
        v = self.a("verify_state", {"run": "R01"})["result"]
        self.assertFalse(v["ok"])
        self.assertEqual(v["archive_manifest"]["mismatches"], ["TRANSCRIPT.md"])
        with open(os.path.join(self.run_dir, "extra.md"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.assertEqual(self.a("verify_state", {"run": "R01"})["result"]["archive_manifest"]["unlisted"], ["extra.md"])
        os.remove(os.path.join(self.run_dir, S.MANIFEST))
        v = self.a("verify_state", {"run": "R01"})["result"]
        self.assertFalse(v["ok"])
        self.assertFalse(v["archive_manifest"]["present"])

    def test_tampered_ledger_fails_chain_and_manifest(self):
        ev = os.path.join(self.run_dir, "memory", "mechanical_state", "event_ledger.jsonl")
        with open(ev, encoding="utf-8") as f:
            lines = f.read().splitlines()
        e = json.loads(lines[-1])
        e["call"] = 999
        lines[-1] = json.dumps(e)
        with open(ev, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        v = self.a("verify_state", {"run": "R01"})
        r = v.get("result", v)
        self.assertFalse(r.get("ok"))

    def test_manifest_tool_never_overwrites(self):
        tool = os.path.join(ROOT, "tools", "archive_manifest.py")
        before = snapshot(self.run_dir)
        w = subprocess.run([sys.executable, "-I", tool, "write", self.run_dir], capture_output=True, text=True)
        self.assertEqual(w.returncode, 1)
        self.assertEqual(snapshot(self.run_dir), before)
        c = subprocess.run([sys.executable, "-I", tool, "check", self.run_dir], capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stdout)

    def test_mcp_server_analyst_role(self):
        env = dict(os.environ, WYRDSTAR_ROLE="analyst", WYRDSTAR_ARCHIVE_ROOT=self.archive)
        env.pop("WYRDSTAR_STATE", None)
        msgs = [{"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "verify_state", "arguments": {"run": "R01"}}},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "check", "arguments": {"run": "R01"}}},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "session_state", "arguments": {}}}]
        before = snapshot(self.archive)
        p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "mcp_server.py")],
                           input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True, env=env)
        out = {m["id"]: m for m in map(json.loads, p.stdout.splitlines())}
        tools = out[1]["result"]["tools"]
        self.assertEqual(sorted(t["name"] for t in tools), sorted(S.ANALYST_TOOLS))
        for t in tools:
            self.assertIn("run", t["inputSchema"]["required"])
            self.assertNotIn("out_root", t["inputSchema"]["properties"])
        v = json.loads(out[2]["result"]["content"][0]["text"])
        self.assertTrue(v["ok"] and v["result"]["archive_manifest"]["ok"])
        self.assertTrue(out[3]["result"]["isError"])
        self.assertTrue(out[4]["result"]["isError"])                  # no run id
        self.assertEqual(snapshot(self.archive), before)


if __name__ == "__main__":
    unittest.main()
