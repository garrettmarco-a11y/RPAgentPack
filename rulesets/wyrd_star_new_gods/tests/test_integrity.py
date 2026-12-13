"""Tests for the invariants in IMPLEMENTATION_CHECKLIST.md:
sealed rolls (generated once, recorded immediately, user-readable, hidden from characters, never altered or rerolled),
engine-state integrity (authoritative state, regenerated snapshots, failed export reported as failed, recovery)."""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from wyrdstar import ledger as L      # noqa: E402
from wyrdstar import session as S     # noqa: E402


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text, mode="w"):
    with open(path, mode, encoding="utf-8") as f:
        f.write(text)



class Base(unittest.TestCase):
    def setUp(self):
        self.project = tempfile.mkdtemp()
        self.ms = os.path.join(self.project, "memory", "mechanical_state")
        self.go = os.path.join(self.project, "memory", "gm_only")
        os.makedirs(self.ms)
        self.state = os.path.join(self.ms, "session.json")
        self.P = L.paths(self.state)

    def call(self, tool, args=None):
        return S.call(tool, args or {}, state_path=self.state)

    def new(self, party=("kesa_orin", "garrick_stone"), foes=None):
        r = self.call("session_new", {"seed": 21, "party": list(party), "foes": foes or []})
        self.assertTrue(r["ok"], r)

    def read_state_text(self):
        return read_text(self.state)


class TestSealedRolls(Base):
    def test_recorded_immediately_and_user_readable_without_export(self):
        self.new()
        r = self.call("draw", {"who": "kesa_orin", "size": 2, "circle": 1, "place": "relic", "roll_id": "t1"})
        self.assertTrue(r["ok"], r)
        entries = L.read_jsonl(self.P["sealed"])
        self.assertEqual(len(entries), 1)
        e = entries[0]
        self.assertEqual((e["kind"], e["roll_id"], e["circle"], e["place"]), ("sealed_roll", "t1", 1, "relic"))
        self.assertEqual(e["die"], r["result"]["scorpion"]["roll"])           # the ledger holds the same die the GM was given
        md = os.path.join(self.go, "SEALED_ROLLS.md")                          # user-readable record exists with NO export call
        self.assertTrue(os.path.exists(md))
        text = read_text(md)
        self.assertIn("Sealed roll 1", text)
        self.assertIn("never from the user", text)
        self.assertIn("WITHHELD from characters", text)

    def test_generated_once_same_die_in_ledger_and_state_is_redacted(self):
        self.new()
        r = self.call("draw", {"who": "kesa_orin", "size": 1, "circle": 1, "place": "entity", "roll_id": "t2"})
        die = r["result"]["scorpion"]["roll"]
        state_text = self.read_state_text()
        log_entry = [e for e in json.loads(state_text)["log"] if e["tool"] == "draw"][0]
        self.assertEqual(log_entry["result"]["scorpion"]["redacted"], "see the sealed ledger")
        self.assertNotIn('"effect"', json.dumps(log_entry["result"]))           # no tier text in the shared state log
        self.assertNotIn('"threshold"', json.dumps(log_entry["result"]))
        ledger_text = read_text(self.P["event"])
        self.assertNotIn("scorpion", ledger_text.replace("sealed_refs", ""))   # the public event ledger holds no sealed content
        self.assertEqual(L.read_jsonl(self.P["sealed"])[0]["die"], die)

    def test_cannot_reroll_with_same_roll_id(self):
        self.new()
        self.assertTrue(self.call("draw", {"who": "kesa_orin", "size": 1, "roll_id": "dup"})["ok"])
        before = L.read_jsonl(self.P["sealed"])
        r = self.call("draw", {"who": "kesa_orin", "size": 1, "roll_id": "dup"})
        self.assertFalse(r["ok"])
        self.assertIn("ROLL_ID_EXISTS", r["error"])
        r = self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "dup"})
        self.assertFalse(r["ok"])
        self.assertEqual(L.read_jsonl(self.P["sealed"]), before)                  # nothing added, nothing changed

    def test_a_second_roll_is_visible_not_silent(self):
        self.new()
        self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "a"})
        self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "b"})
        self.assertEqual([e["roll_id"] for e in L.read_jsonl(self.P["sealed"])], ["a", "b"])

    def test_ledger_tamper_is_detected(self):
        self.new()
        self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "x"})
        self.call("scorpion", {"circle": 2, "place": "relic", "roll_id": "y"})
        self.assertTrue(L.verify_chain(self.P["sealed"])["ok"])
        lines = read_text(self.P["sealed"]).splitlines()
        e = json.loads(lines[0])
        e["die"] = 10 if e["die"] != 10 else 9                                    # edit a recorded die
        lines[0] = json.dumps(e, sort_keys=True, separators=(",", ":"))
        write_text(self.P["sealed"], "\n".join(lines) + "\n")
        v = L.verify_chain(self.P["sealed"])
        self.assertFalse(v["ok"])
        r = self.call("verify_state")
        self.assertFalse(r["result"]["ok"])
        self.assertFalse(r["result"]["sealed_ledger"]["ok"])

    def test_deleting_a_ledger_line_is_detected(self):
        self.new()
        for i in range(3):
            self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "r%d" % i})
        lines = read_text(self.P["sealed"]).splitlines()
        write_text(self.P["sealed"], "\n".join([lines[0], lines[2]]) + "\n")
        self.assertFalse(L.verify_chain(self.P["sealed"])["ok"])

    def test_disclosure_is_append_only_and_tracked_separately(self):
        self.new()
        self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "d1"})
        first = L.read_jsonl(self.P["sealed"])[0]
        r = self.call("sealed_disclose", {"ref": "d1", "how": "the hum became a voice"})
        self.assertTrue(r["ok"], r)
        entries = L.read_jsonl(self.P["sealed"])
        self.assertEqual(entries[0], first)                                       # original untouched
        self.assertEqual(entries[1]["kind"], "disclosure")
        self.assertTrue(L.verify_chain(self.P["sealed"])["ok"])
        self.assertIn("DISCLOSED to characters", read_text(os.path.join(self.go, "SEALED_ROLLS.md")))

    def test_player_filtering(self):
        self.new()
        r = self.call("draw", {"who": "kesa_orin", "size": 1, "roll_id": "pf"})
        safe = S.player_safe(r)
        flat = json.dumps(safe)
        for forbidden in ("scorpion", "sealed_ref", "threshold", '"effect"'):
            self.assertNotIn(forbidden, flat)
        r2 = self.call("sealed_inspect")
        self.assertEqual(S.player_safe(r2)["result"], {"hidden": "GM-only result withheld"})


class TestSealedChoice(Base):
    OPTS = ["ZQX-alpha-variant", "ZQX-beta-variant", "ZQX-gamma-variant"]

    def choose(self, rid="v1", **extra):
        return self.call("sealed_choice", dict({"roll_id": rid, "options": self.OPTS}, **extra))

    def test_choice_is_recorded_only_in_the_sealed_ledger(self):
        self.new()
        r = self.choose()
        self.assertTrue(r["ok"], r)
        res = r["result"]
        self.assertTrue(res["gm_only"])
        self.assertIn(res["chosen"], self.OPTS)
        e = L.read_jsonl(self.P["sealed"])[0]
        self.assertEqual((e["kind"], e["tool"], e["roll_id"], e["chosen"], e["index"]),
                         ("sealed_roll", "sealed_choice", "v1", res["chosen"], res["index"]))
        self.assertIn(res["chosen"], read_text(os.path.join(self.go, "SEALED_ROLLS.md")))    # written at once, no export needed
        self.assertTrue(self.call("mechanics_export")["ok"])
        for path in (self.state, self.P["event"], self.P["last_good"], os.path.join(self.ms, "ROLL_LEDGER.md")):
            self.assertNotIn("ZQX", read_text(path), path)                                   # no option text in shared records
        self.assertIn("(a sealed choice was made)", read_text(os.path.join(self.ms, "ROLL_LEDGER.md")))
        v = self.call("verify_state")["result"]
        self.assertTrue(v["ok"], v)

    def test_reusing_a_roll_id_is_refused(self):
        self.new()
        self.assertTrue(self.choose("dup")["ok"])
        before = L.read_jsonl(self.P["sealed"])
        r = self.choose("dup")
        self.assertFalse(r["ok"])
        self.assertIn("ROLL_ID_EXISTS", r["error"])
        self.assertTrue(self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "s1"})["ok"])
        r = self.choose("s1")                                                                # shared id space with sealed rolls
        self.assertFalse(r["ok"])
        self.assertIn("ROLL_ID_EXISTS", r["error"])
        self.assertEqual(L.read_jsonl(self.P["sealed"])[:len(before)], before)

    def test_bad_arguments_are_refused_and_nothing_is_recorded(self):
        self.new()
        bad = [{"roll_id": "", "options": self.OPTS},
               {"roll_id": "b1", "options": ["only-one"]},
               {"roll_id": "b2", "options": ["same", "same"]},
               {"roll_id": "b3", "options": self.OPTS, "weights": [1, 2]},
               {"roll_id": "b4", "options": self.OPTS, "weights": [1, 0, 1]},
               {"roll_id": "b5", "options": self.OPTS, "weights": [1, 1.5, 1]}]
        for args in bad:
            r = self.call("sealed_choice", args)
            self.assertFalse(r["ok"], args)
        self.assertEqual(L.read_jsonl(self.P["sealed"]), [])

    def test_weights_are_used_and_the_draw_comes_from_the_engine_rng(self):
        from wyrdstar import engine as E
        rng = E.RNG(5)
        picks = [rng.pick([1, 999]) for _ in range(200)]
        self.assertGreater(picks.count(1), 190)
        self.assertEqual([E.RNG(9).pick([1, 1, 1]) for _ in range(1)], [E.RNG(9).pick([1, 1, 1])])   # replayable from the seed
        self.new()
        rolls_before = json.loads(self.read_state_text())["rolls"]
        self.assertTrue(self.choose("w", weights=[1, 1, 1])["ok"])
        self.assertEqual(json.loads(self.read_state_text())["rolls"], rolls_before + 1)          # RNG state advanced and saved

    def test_gm_only_and_player_filtering(self):
        self.assertIn("sealed_choice", S.GM_ONLY_TOOLS)
        self.new()
        r = self.choose("pf")
        flat = json.dumps(S.player_safe(r))
        self.assertNotIn("ZQX", flat)
        self.assertNotIn("chosen", flat)


class TestConcurrency(Base):
    def test_parallel_engine_processes_lose_no_update(self):
        import subprocess
        self.new()
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from wyrdstar import session as S\n"
                "for i in range(8):\n"
                "    r = S.call('roll', {'pool': 3, 'difficulty': 1, 'label': sys.argv[3] + str(i)}, state_path=sys.argv[2])\n"
                "    assert r['ok'], r\n")
        procs = [subprocess.Popen([sys.executable, "-c", code, os.path.join(ROOT, "engine"), self.state, "p%d-" % n])
                 for n in range(4)]
        self.assertEqual([p.wait(timeout=120) for p in procs], [0, 0, 0, 0])
        st = json.loads(self.read_state_text())
        self.assertEqual(st["calls"], 32)                                  # every call landed: no lost update
        self.assertEqual(len([e for e in st["log"] if e["tool"] == "roll"]), 32)
        self.assertEqual(L.verify_chain(self.P["event"])["count"], 33)     # session_new + 32
        v = self.call("verify_state")["result"]
        self.assertTrue(v["ok"], v)
        leftovers = [f for f in os.listdir(self.ms) if f.endswith((".tmp", ".lock", ".new"))]
        self.assertEqual(leftovers, [])

    def test_busy_lock_refuses_and_changes_nothing(self):
        self.new()
        before = (self.read_state_text(), read_text(self.P["event"]))
        old = L.LOCK_TIMEOUT
        L.LOCK_TIMEOUT = 0.2
        try:
            with L.session_lock(self.state):
                r = self.call("roll", {"pool": 2, "difficulty": 1})
        finally:
            L.LOCK_TIMEOUT = old
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "STATE_LOCKED")
        self.assertEqual((self.read_state_text(), read_text(self.P["event"])), before)
        self.assertTrue(self.call("roll", {"pool": 2, "difficulty": 1})["ok"])   # released afterwards

    def test_stale_lock_is_removed_and_reported(self):
        import time
        self.new()
        lp = L.lock_path(self.state)
        write_text(lp, json.dumps({"pid": 999999, "token": "dead"}))
        old = time.time() - L.LOCK_STALE_AFTER - 5
        os.utime(lp, (old, old))
        r = self.call("roll", {"pool": 2, "difficulty": 1})
        self.assertTrue(r["ok"], r)
        self.assertIn("stale session lock", r["lock_warning"])
        self.assertFalse(os.path.exists(lp))

    def test_ledger_changed_during_call_is_not_saved(self):
        self.new()
        state_before = self.read_state_text()
        real = S.TOOLS["note"]

        def intruder(state, **kw):                     # another (lock-ignoring) writer appends while this call runs
            L.append(self.P["event"], {"kind": "call", "call": 99, "tool": "intruder", "state_hash": "x"})
            return real(state, **kw)
        S.TOOLS["note"] = intruder
        try:
            r = self.call("note", {"text": "hello"})
        finally:
            S.TOOLS["note"] = real
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "STALE_WRITE")
        self.assertEqual(self.read_state_text(), state_before)             # nothing overwritten

    def test_lock_released_after_a_failed_call_and_temp_names_are_unique(self):
        self.new()
        self.assertFalse(self.call("check", {"who": "nobody", "attribute": "Mind", "ability": "Lore", "difficulty": 1})["ok"])
        self.assertFalse(os.path.exists(L.lock_path(self.state)))
        names = {L._tmp_name(self.state) for _ in range(50)}
        self.assertEqual(len(names), 50)
        self.assertTrue(all(str(os.getpid()) in n for n in names))


class TestStateIntegrity(Base):
    def test_every_mechanical_call_is_ledgered_with_state_hash(self):
        self.new()
        self.call("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 1})
        self.call("reserve", {"who": "kesa_orin", "op": "spend", "amount": 1})
        ev = L.read_jsonl(self.P["event"])
        self.assertEqual([e["kind"] for e in ev], ["session_new", "call", "call"])
        self.assertEqual(ev[-1]["state_hash"], L.state_hash(json.loads(self.read_state_text())))
        self.assertTrue(L.verify_chain(self.P["event"])["ok"])
        self.assertTrue(self.call("verify_state")["result"]["state_matches_ledger"]["consistent"])

    def test_hand_edit_blocks_mechanics_but_allows_read_only(self):
        self.new()
        self.call("reserve", {"who": "kesa_orin", "op": "spend", "amount": 1})
        st = json.loads(self.read_state_text())
        st["combatants"]["kesa_orin"]["reserve"] = 6                              # an out-of-band edit
        write_text(self.state, json.dumps(st, indent=1))
        r = self.call("attack", {"attacker": "garrick_stone", "target": "kesa_orin", "weapon": "sword"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "STATE_INCONSISTENT")
        self.assertIn("STOP", r["error"])
        self.assertTrue(self.call("session_state")["ok"])                         # reading still works, with a warning
        self.assertIn("integrity_warning", self.call("session_state")["result"])
        self.assertFalse(self.call("verify_state")["result"]["ok"])

    def test_recovery_needs_user_approval_preserves_files_and_is_ledgered(self):
        self.new()
        self.call("reserve", {"who": "kesa_orin", "op": "spend", "amount": 1})
        good_reserve_before = json.loads(read_text(self.P["last_good"]))["combatants"]["kesa_orin"]["reserve"]
        st = json.loads(self.read_state_text())
        st["combatants"]["kesa_orin"]["reserve"] = 99
        write_text(self.state, json.dumps(st, indent=1))
        no = self.call("recover_state", {})
        self.assertFalse(no["ok"])
        self.assertEqual(no["code"], "APPROVAL_REQUIRED")
        self.assertEqual(json.loads(self.read_state_text())["combatants"]["kesa_orin"]["reserve"], 99)   # nothing touched
        yes = self.call("recover_state", {"user_approval": "Yes, restore the last good state.", "reason": "hand edit"})
        self.assertTrue(yes["ok"], yes)
        saved = os.path.join(self.ms, yes["result"]["discarded_state_saved_as"])
        self.assertEqual(json.loads(read_text(saved))["combatants"]["kesa_orin"]["reserve"], 99)  # kept, not deleted
        self.assertEqual(json.loads(self.read_state_text())["combatants"]["kesa_orin"]["reserve"], good_reserve_before)
        last = L.read_jsonl(self.P["event"])[-1]
        self.assertEqual(last["kind"], "recovery")
        self.assertIn("Yes, restore", last["user_approval"])
        self.assertTrue(self.call("verify_state")["result"]["state_matches_ledger"]["consistent"])
        self.assertTrue(self.call("reserve", {"who": "kesa_orin", "op": "gain", "amount": 1})["ok"])      # play can continue

    def test_corrupt_state_stops_progression_and_never_rebuilds_from_snapshots(self):
        self.new()
        self.call("mechanics_export")
        write_text(self.state, "{ this is not json")
        r = self.call("attack", {"attacker": "garrick_stone", "target": "kesa_orin", "weapon": "sword"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "STATE_CORRUPT")
        self.assertIn("Never rebuild from snapshots", r["error"])
        self.assertEqual(read_text(self.state), "{ this is not json")   # not silently replaced
        self.assertTrue(os.path.exists(os.path.join(self.ms, "CHARACTER_MECHANICS.md")))   # snapshots exist but are not used as state
        self.assertTrue(self.call("recover_state", {"user_approval": "approved by the user"})["ok"])

    def test_missing_last_good_is_reported_not_reconstructed(self):
        self.new()
        os.remove(self.P["last_good"])
        write_text(self.state, "garbage")
        r = self.call("recover_state", {"user_approval": "approved by the user"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "NO_LAST_GOOD")

    def test_session_new_archives_previous_session_instead_of_overwriting(self):
        self.new()
        self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "old"})
        r = self.call("session_new", {"seed": 5, "party": ["tobin_vale"]})
        self.assertEqual(r["result"]["archived_previous_session_as"], "previous_1")
        self.assertTrue(os.path.exists(os.path.join(self.ms, "previous_1", "session.json")))
        self.assertTrue(os.path.exists(os.path.join(self.ms, "previous_1", "event_ledger.jsonl")))
        self.assertTrue(os.path.exists(os.path.join(self.go, "previous_1", "sealed_ledger.jsonl")))
        self.assertEqual(L.read_jsonl(self.P["sealed"]), [])                      # the new session starts a fresh sealed ledger


    def test_session_new_after_the_state_file_was_deleted_still_archives_the_ledger(self):
        self.new()
        self.call("scorpion", {"circle": 1, "place": "relic", "roll_id": "keep"})
        os.remove(self.state)                                                     # someone deletes the state file by hand
        r = self.call("session_new", {"seed": 6, "party": ["tobin_vale"]})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["archived_previous_session_as"], "previous_1")
        self.assertTrue(os.path.exists(os.path.join(self.ms, "previous_1", "event_ledger.jsonl")))
        self.assertTrue(os.path.exists(os.path.join(self.go, "previous_1", "sealed_ledger.jsonl")))
        self.assertEqual(len(L.read_jsonl(os.path.join(self.go, "previous_1", "sealed_ledger.jsonl"))), 1)   # the sealed roll survives


class TestSnapshots(Base):
    def test_snapshots_regenerate_from_state_and_verify(self):
        self.new(foes=[{"id": "g", "name": "Guardian", "template": "T1 veteran", "type": "Construct"}])
        self.call("attack", {"attacker": "garrick_stone", "target": "g", "weapon": "sword"})
        r = self.call("mechanics_export")
        self.assertTrue(r["ok"], r)
        self.assertTrue(r["result"]["saved"] and r["result"]["verified"])
        v = self.call("verify_state")["result"]
        self.assertTrue(v["snapshots"]["ok"], v["snapshots"])
        # a read-only call and another export must not make the snapshots stale
        self.call("session_state")
        self.assertTrue(self.call("verify_state")["result"]["snapshots"]["ok"])

    def test_state_change_makes_snapshots_stale_and_export_fixes_it(self):
        self.new()
        self.call("mechanics_export")
        self.call("reserve", {"who": "kesa_orin", "op": "spend", "amount": 2})
        v = self.call("verify_state")["result"]["snapshots"]
        self.assertFalse(v["ok"])
        self.call("mechanics_export")
        self.assertTrue(self.call("verify_state")["result"]["snapshots"]["ok"])

    def test_hand_edited_snapshot_is_detected_and_overwritten_by_regeneration(self):
        self.new()
        self.call("mechanics_export")
        path = os.path.join(self.ms, "PARTY_RESOURCES.md")
        write_text(path, "\n| Kesa | 99/99 | 0 | 0 | 9/9 | - |\n", "a")
        v = self.call("verify_state")["result"]["snapshots"]
        self.assertFalse(v["ok"])
        self.assertEqual(v["problems"][0]["file"], "memory/mechanical_state/PARTY_RESOURCES.md")
        self.call("mechanics_export")
        self.assertNotIn("99/99", read_text(path))
        # the authoritative state never read the snapshot
        self.assertEqual(json.loads(self.read_state_text())["combatants"]["kesa_orin"]["reserve"], 6)

    def test_failed_export_is_reported_as_failed_not_saved(self):
        self.new()
        blocked = tempfile.mkdtemp()
        write_text(os.path.join(blocked, "memory"), "a file where a folder must go")
        r = self.call("mechanics_export", {"out_root": blocked})
        self.assertFalse(r["ok"])
        self.assertIn("EXPORT FAILED", r["error"])
        self.assertIn("saved: false", r["error"])
        self.assertNotIn("result", r)


class TestNoSessionAndErrors(Base):
    def test_no_session_is_a_clear_error(self):
        r = self.call("attack", {"attacker": "a", "target": "b"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "NO_SESSION")

    def test_ledger_chain_valid_after_a_whole_scene(self):
        self.new(foes=[{"id": "g", "name": "Guardian", "template": "T1 veteran", "type": "Construct"}])
        self.call("initiative")
        self.call("attack", {"attacker": "garrick_stone", "target": "g", "weapon": "sword"})
        self.call("draw", {"who": "kesa_orin", "size": 1, "roll_id": "scene"})
        self.call("next_round")
        self.call("mechanics_export")
        v = self.call("verify_state")["result"]
        self.assertTrue(v["ok"], v)
        self.assertTrue(v["event_ledger"]["ok"] and v["sealed_ledger"]["ok"])
        self.assertTrue(v["last_good_exists"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
