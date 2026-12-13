"""Engine 0.28-playtest (post-R01 fixes, CHG-083): a working's difficulty in `cast`, a visible +3 bonus cap, and
`session_break` (RUL-50, RUL-51). Rulings: rules/RULINGS.md."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from wyrdstar import session as S         # noqa: E402
from test_engine_027 import Base          # noqa: E402


def working_tests(test, events):
    return [t for e in events if e.get("tool") == "cast" for t in (e.get("tests") or [])]


class TestWorkingDifficulty(Base):
    def test_default_difficulty_unchanged(self):
        self.new()
        r = self.ok("cast", {"caster": "mirelle_dask", "kind": "working", "level": 1})
        self.assertEqual(r["roll"]["difficulty"], 1)                       # level 1-2 working: difficulty 1, as before
        self.assertEqual(r["difficulty_breakdown"]["parts"], {})

    def test_gm_difficulty_used_and_recorded_for_marks(self):
        self.new()
        r = self.ok("cast", {"caster": "mirelle_dask", "kind": "working", "level": 1, "difficulty": 2})
        self.assertEqual(r["roll"]["difficulty"], 2)
        self.assertTrue(r["difficulty_breakdown"]["parts"]["set_by_gm"])
        self.assertEqual(r["difficulty_breakdown"]["parts"]["level_default"], 1)
        tests = working_tests(self, self.events())
        self.assertEqual(tests[-1]["ability"], "Working")
        self.assertEqual(tests[-1]["difficulty"], 2)
        rep = self.ok("marks_report", {"who": "mirelle_dask"})
        work = rep["characters"]["mirelle_dask"]["Working"]["tests"][-1]
        self.assertEqual(work["difficulty"], 2)                             # difficulty 2 vs Working 2: challenging
        self.assertIsNotNone(work["mark"])

    def test_difficulty_refused_where_it_does_not_apply(self):
        self.new()
        before = self.load()
        bad = self.call("cast", {"caster": "mirelle_dask", "kind": "spell", "spell": "Spark", "difficulty": 2})
        self.assertFalse(bad["ok"])
        self.assertIn("only to kind='working'", bad["error"])
        bad = self.call("cast", {"caster": "mirelle_dask", "kind": "working", "level": 1, "difficulty": 9})
        self.assertFalse(bad["ok"])
        bad = self.call("cast", {"caster": "mirelle_dask", "kind": "working", "level": 1, "difficulty": 2,
                                 "harm_kind": "Wound", "target": "garrick_stone"})
        self.assertFalse(bad["ok"])
        self.assertIn("Defense", bad["error"])
        self.assertEqual(self.load()["combatants"], before["combatants"])   # nothing was changed


class TestBonusCapIsVisible(Base):
    def fill_to_cap(self):
        self.ok("willpower", {"who": "mirelle_dask", "effect": "dice"})      # +2
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})       # +1: 3 banked

    def test_aid_dropped_by_cap_is_reported_on_aid_and_next_roll(self):
        self.new()
        self.fill_to_cap()
        r = self.ok("aid", {"helper": "garrick_stone", "ally": "mirelle_dask"})
        self.assertEqual(r["ally_bonus_dice"], 3)
        self.assertEqual(r["cap_dropped"]["dice"], 1)
        self.assertEqual(r["cap_dropped"]["from"][0]["source"], "Aid from Garrick Stone")
        r = self.ok("check", {"who": "mirelle_dask", "attribute": "Soul", "ability": "Persuasion", "difficulty": 2})
        pb = r["pool_breakdown"]
        self.assertEqual(pb["bonus_dice"], 3)
        self.assertEqual(pb["cap_dropped"]["dice"], 1)
        self.assertEqual(pb["cap_dropped"]["from"][0]["source"], "Aid from Garrick Stone")
        r = self.ok("check", {"who": "mirelle_dask", "attribute": "Soul", "ability": "Persuasion", "difficulty": 2})
        self.assertNotIn("cap_dropped", r["pool_breakdown"])                # reported once, then gone

    def test_no_report_when_nothing_dropped(self):
        self.new()
        r = self.ok("aid", {"helper": "garrick_stone", "ally": "mirelle_dask"})
        self.assertNotIn("cap_dropped", r)
        r = self.ok("check", {"who": "mirelle_dask", "attribute": "Soul", "ability": "Persuasion", "difficulty": 2})
        self.assertEqual(r["pool_breakdown"]["bonus_dice"], 1)
        self.assertNotIn("cap_dropped", r["pool_breakdown"])

    def test_drop_report_lapses_with_the_scene(self):
        self.new()
        self.fill_to_cap()
        self.ok("aid", {"helper": "garrick_stone", "ally": "mirelle_dask"})
        self.ok("scene_set", {"name": "next scene"})
        self.assertEqual(self.load()["combatants"]["mirelle_dask"].get("cap_dropped"), [])


class TestSessionBreak(Base):
    def test_resets_calls_clears_belief_dice_and_lists_other_bonuses(self):
        self.new()
        self.ok("belief_call", {"who": "garrick_stone", "belief": "1"})
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})
        self.ok("willpower", {"who": "mirelle_dask", "effect": "dice"})      # +2 Willpower: not a Belief die
        r = self.ok("session_break", {"label": "Session 2 init"})
        self.assertEqual(r["play_session"], 2)
        self.assertEqual(r["label"], "Session 2 init")
        self.assertEqual(set(r["belief_calls_reset"]), {"garrick_stone", "mirelle_dask"})
        cleared = {x["id"]: x["belief_dice_cleared"] for x in r["belief_dice_cleared"]}
        self.assertEqual(cleared, {"garrick_stone": 1, "mirelle_dask": 1})
        still = {x["id"]: x["bonus_dice"] for x in r["bonuses_still_banked"]}
        self.assertEqual(still, {"mirelle_dask": 2})
        st = self.load()
        self.assertEqual(st["combatants"]["garrick_stone"]["bonus_dice"], 0)
        self.assertEqual(st["combatants"]["mirelle_dask"]["bonus_dice"], 2)
        self.assertEqual(st["belief_calls"], {})
        again = self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})   # RUL-50: callable again
        self.assertEqual(again["bonus_dice"], 3)

    def test_used_belief_die_is_not_cleared_twice(self):
        self.new()
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})
        self.ok("check", {"who": "mirelle_dask", "attribute": "Soul", "ability": "Persuasion", "difficulty": 2})
        r = self.ok("session_break")
        self.assertEqual(r["belief_dice_cleared"], [])
        self.assertEqual(r["bonuses_still_banked"], [])

    def test_logged_and_snapshot_safe(self):
        self.new()
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})
        self.ok("session_break", {"label": "S2"})
        ev = [e for e in self.events() if e.get("tool") == "session_break"]
        self.assertEqual(len(ev), 1)
        self.assertTrue(self.ok("mechanics_export")["saved"])
        self.assertTrue(self.ok("verify_state")["ok"])

    def test_gm_only(self):
        self.assertIn("session_break", S.GM_ONLY_TOOLS)
        self.assertNotIn("session_break", S.PLAYER_TOOLS)
        self.assertNotIn("session_break", S.ANALYST_TOOLS)
        self.new()
        env = dict(os.environ, WYRDSTAR_ROLE="player", WYRDSTAR_STATE=self.state)
        out = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "run_tool.py"),
                              json.dumps({"name": "session_break", "input": {}})],
                             capture_output=True, text=True, env=env, check=True)
        r = json.loads(out.stdout)
        self.assertFalse(r["ok"])
        self.assertIn("GM-only tool: session_break", r["error"])

    def test_legacy_state_without_belief_bank_lists_bonus(self):
        self.new()
        st = self.load()
        st["combatants"]["mirelle_dask"]["bonus_dice"] = 1                    # a pre-0.28 banked Belief die
        st["combatants"]["mirelle_dask"].pop("belief_bank", None)
        st["belief_calls"] = {"mirelle_dask": ["I keep my word, even to those who do not deserve it."]}
        r = S.session_break(st)
        self.assertEqual(r["belief_dice_cleared"], [])                       # the source is unknown, so it is listed
        self.assertEqual([x["id"] for x in r["bonuses_still_banked"]], ["mirelle_dask"])
        self.assertEqual(st["belief_calls"], {})


if __name__ == "__main__":
    unittest.main()
