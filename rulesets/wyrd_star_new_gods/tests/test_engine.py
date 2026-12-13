import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from wyrdstar import engine as E          # noqa: E402
from wyrdstar import session as S         # noqa: E402


def make_state(party=("tobin_vale",), foes=None, seed=7):
    res = S.session_new(None, name="test", seed=seed, party=list(party), foes=foes or [])
    return res["_new_state"]


class TestDice(unittest.TestCase):
    def test_bonus_successes_from_pairs_of_tens(self):
        r = E.roll_pool(E.RNG(1), 5, forced=[8, 9, 10, 10, 3])
        self.assertEqual((r["successes"], r["tens"], r["bonus"]), (5, 2, 1))

    def test_three_tens_give_one_bonus(self):
        r = E.roll_pool(E.RNG(1), 4, forced=[10, 10, 10, 2])
        self.assertEqual(r["successes"], 4)

    def test_snag(self):
        self.assertTrue(E.roll_pool(E.RNG(1), 4, forced=[1, 1, 2, 8])["snag"])
        self.assertFalse(E.roll_pool(E.RNG(1), 4, forced=[1, 8, 9, 2])["snag"])
        self.assertTrue(E.roll_pool(E.RNG(1), 3, forced=[1, 4, 5])["snag"])  # a 1 with no successes

    def test_chance_die(self):
        self.assertEqual(E.roll_pool(E.RNG(1), 0, forced=[10])["successes"], 1)
        self.assertEqual(E.roll_pool(E.RNG(1), -2, forced=[9])["successes"], 0)

    def test_outcomes_by_margin(self):
        for diff, expect in ((2, "clean_success"), (3, "success_with_complication"), (4, "near_miss"), (5, "failure_with_consequence")):
            r = E.resolve(E.RNG(1), 3, diff, forced=[8, 8, 8])
            self.assertEqual(r["outcome"], expect)
        r = E.resolve(E.RNG(1), 3, 2, forced=[8, 8, 8])
        self.assertEqual(r["edges"], 1)

    def test_determinism(self):
        a = [E.roll_pool(E.RNG(42), 6)["dice"] for _ in range(3)]
        b = [E.roll_pool(E.RNG(42), 6)["dice"] for _ in range(3)]
        self.assertEqual(a, b)

    def test_rng_state_roundtrip(self):
        r1 = E.RNG(5)
        [r1.d10() for _ in range(4)]
        r2 = E.RNG(5, state=json.loads(json.dumps(r1.state())))
        self.assertEqual([r1.d10() for _ in range(5)], [r2.d10() for _ in range(5)])


class TestOdds(unittest.TestCase):
    def test_quick_start_table(self):
        table = {(4, 1): .76, (5, 1): .83, (6, 1): .88, (7, 1): .92, (4, 2): .35, (5, 2): .47, (6, 2): .58, (7, 2): .67,
                 (4, 3): .11, (5, 3): .20, (6, 3): .29, (7, 3): .39, (4, 4): .03, (5, 4): .07, (6, 4): .12, (7, 4): .19}
        for (p, d), v in table.items():
            self.assertAlmostEqual(E.odds(p, d)["p_success"], v, delta=0.011, msg=(p, d))

    def test_snag_rates(self):
        self.assertAlmostEqual(E.odds(5, 2)["p_snag"], 0.127, delta=0.003)

    def test_monte_carlo_matches_exact(self):
        rng = E.RNG(3)
        n = 20000
        hits = sum(1 for _ in range(n) if E.resolve(rng, 6, 2)["succeeded"])
        self.assertAlmostEqual(hits / n, E.odds(6, 2)["p_success"], delta=0.012)


class TestHarm(unittest.TestCase):
    def setUp(self):
        self.c = E.derive_pc({"id": "x", "name": "X", "attributes": {"Body": 3, "Mind": 2, "Soul": 2}, "abilities": {}})

    def test_track_size(self):
        self.assertEqual(len(self.c["track"]), 8)

    def test_penalties(self):
        for marks, pen in ((4, 0), (5, 1), (6, 2), (7, 3)):
            self.c["track"] = ["W"] * marks + [""] * (8 - marks)
            self.assertEqual(E.wound_penalty(self.c), pen, marks)

    def test_armor_downgrades_boxes(self):
        r = E.apply_harm(self.c, "Wound", 2, armor=1)
        self.assertEqual(r["marked"], {"B": 1, "W": 1, "S": 0})
        r = E.apply_harm(self.c, "Bruise", 1, armor=1)
        self.assertEqual(r["marked"]["B"], 0)  # absorbed

    def test_piercing_lowers_armor(self):
        r = E.apply_harm(self.c, "Wound", 2, armor=2, piercing=1)
        self.assertEqual(r["armor_applied"], 1)

    def test_overflow_upgrades(self):
        self.c["track"] = ["B"] * 8
        E.apply_harm(self.c, "Wound", 1)
        self.assertEqual(self.c["track"].count("W"), 1)
        self.c["track"] = ["W"] * 8
        E.apply_harm(self.c, "Wound", 1)
        self.assertEqual(self.c["track"].count("S"), 1)

    def test_out_vs_dying(self):
        self.c["track"] = ["W"] * 7 + ["B"]
        self.assertTrue(E.is_out(self.c))
        self.assertFalse(E.is_dying(self.c))
        self.c["track"] = ["W"] * 7 + ["S"]
        self.assertTrue(E.is_dying(self.c))

    def test_heal(self):
        self.c["track"] = ["W", "W", "B", "S", "", "", "", ""]
        r = E.heal(self.c, 3)
        self.assertEqual(r["healed"], 3)
        self.assertEqual(self.c["track"].count("S"), 1)  # Severe not healed by default


class TestCharacters(unittest.TestCase):
    EXPECT = {"tobin_vale": (1, 7, 3, 5), "kesa_orin": (1, 8, 5, 4), "brother_halloran": (1, 7, 5, 4),
              "mirelle_dask": (1, 7, 6, 4), "garrick_stone": (2, 9, 4, 5), "wren_tallow": (2, 8, 3, 4)}

    def test_derived_stats_match_kits(self):
        for cid, (d, h, w, ap) in self.EXPECT.items():
            c = E.derive_pc(S.load_character(cid))
            self.assertEqual((c["defense"], c["health_max"], c["willpower_max"], c["ap_max"]), (d, h, w, ap), cid)

    def test_creation_budgets(self):
        for cid in self.EXPECT:
            ch = S.load_character(cid)
            self.assertEqual(sum(v - 1 for v in ch["attributes"].values()), 5, cid)
            self.assertEqual(sum(ch["abilities"].values()), 12, cid)
            self.assertLessEqual(max(ch["abilities"].values()), 3, cid)

    def test_known_spells_exist_and_access_respected(self):
        for cid in self.EXPECT:
            ch = S.load_character(cid)
            self.assertLessEqual(len(ch["spells"]), ch["access"], cid)
            for sp in ch["spells"]:
                self.assertIn(sp, E.TABLES["spells"])


class TestFoes(unittest.TestCase):
    def test_adventure_stat_blocks(self):
        specs = [
            ({"id": "g", "name": "Guardian", "template": "T1 veteran", "type": "Construct"}, (4, 3, 10, 2)),
            ({"id": "s", "name": "Scavengers", "template": "T1 mook", "roles": ["Thug"], "group": True}, (4, 1, 4, 3)),
            ({"id": "r", "name": "Rival", "template": "T1 veteran", "roles": ["Caster"]}, (4, 2, 4, 3)),
            ({"id": "e", "name": "Echo", "template": "T1 mook", "type": "Ghost"}, (4, 1, 3, 3)),
            ({"id": "y", "name": "Splinter", "template": "T1 mook", "type": "Demon", "roles": ["Thug"]}, (5, 1, 4, 3)),
            ({"id": "h", "name": "Hunter", "template": "T2 veteran", "roles": ["Skirmisher", "Leader"]}, (6, 3, 6, 4)),
        ]
        for spec, (pool, d, h, ap) in specs:
            f = E.derive_foe(spec)
            self.assertEqual((f["pools"]["attack"], f["defense"], f["health_max"], f["ap_max"]), (pool, d, h, ap), spec["name"])


class TestScorpion(unittest.TestCase):
    def test_trigger_rates(self):
        rng = E.RNG(11)
        n = 20000
        for circle, p in ((1, .10), (2, .20), (3, .30)):
            hits = sum(1 for _ in range(n) if E.scorpion_check(rng, circle, "relic")["triggered"])
            self.assertAlmostEqual(hits / n, p, delta=0.015, msg=circle)

    def test_tier_math(self):
        rng = E.RNG(1)
        t = lambda **k: E.scorpion_check(rng, forced_roll=1, place="relic", **k)["tier"]
        self.assertEqual(t(circle=1), 1)
        self.assertEqual(t(circle=2, main_failed=True, pushed=True), 4)
        self.assertEqual(t(circle=2, main_failed=True, pushed=True, willpower_spent=1), 3)
        self.assertEqual(t(circle=2, working_rating=3), 1)
        self.assertEqual(t(circle=3, main_failed=True, pushed=True), 5)
        self.assertEqual(t(circle=1, willpower_spent=3), 1)

    def test_not_triggered_has_no_effect(self):
        r = E.scorpion_check(E.RNG(1), 1, "physical", forced_roll=9)
        self.assertFalse(r["triggered"])
        self.assertIsNone(r["effect"])

    def test_gm_only_flag(self):
        self.assertTrue(E.scorpion_check(E.RNG(1), 1, "entity")["gm_only"])


class TestSessionTools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "s.json")

    def call(self, tool, args=None):
        return S.call(tool, args or {}, state_path=self.path)

    def new(self, party=("tobin_vale", "garrick_stone"), foes=None):
        r = self.call("session_new", {"seed": 5, "party": list(party), "foes": foes or [
            {"id": "thug", "name": "Scavenger", "template": "T1 mook", "roles": ["Thug"]}]})
        self.assertTrue(r["ok"], r)

    def test_cast_costs_reserve_and_ap(self):
        self.new()
        self.call("initiative")      # RUL-28: AP is spent only during an exchange
        r = self.call("cast", {"caster": "tobin_vale", "spell": "Kinetic Ward", "target": "garrick_stone"})
        self.assertTrue(r["ok"], r)
        res = r["result"]
        self.assertEqual((res["reserve_spent"], res["ap_spent"], res["reserve_left"]), (2, 2, 2))
        self.assertEqual(res["pool_breakdown"]["base"], 7)
        self.assertEqual(res["difficulty_breakdown"]["difficulty"], 1)

    def test_unknown_spell_and_reserve_limits(self):
        self.new()
        self.assertFalse(self.call("cast", {"caster": "tobin_vale", "spell": "Spark"})["ok"])
        self.assertTrue(self.call("cast", {"caster": "tobin_vale", "spell": "Aether Sight"})["ok"])
        self.assertTrue(self.call("cast", {"caster": "tobin_vale", "spell": "Kinetic Ward"})["ok"])  # reserve 4 -> 1 -> ... check below
        st = S.load_state(self.path)
        self.assertEqual(st["combatants"]["tobin_vale"]["reserve"], 1)
        r = self.call("cast", {"caster": "tobin_vale", "spell": "Kinetic Ward"})
        self.assertFalse(r["ok"])

    def test_spent_condition_at_zero(self):
        self.new()
        self.call("reserve", {"who": "tobin_vale", "op": "spend", "amount": 4})
        st = S.load_state(self.path)
        self.assertIn("Spent", E.condition_names(st["combatants"]["tobin_vale"]))
        self.call("reserve", {"who": "tobin_vale", "op": "gain", "amount": 1})
        st = S.load_state(self.path)
        self.assertNotIn("Spent", E.condition_names(st["combatants"]["tobin_vale"]))

    def test_spent_counts_uncommitted_reserve(self):
        self.new()
        self.call("reserve", {"who": "tobin_vale", "op": "commit", "amount": 2})
        self.call("reserve", {"who": "tobin_vale", "op": "spend", "amount": 2})
        st = S.load_state(self.path)
        self.assertIn("Spent", E.condition_names(st["combatants"]["tobin_vale"]))

    def test_commit_limit(self):
        self.new()
        self.assertTrue(self.call("reserve", {"who": "tobin_vale", "op": "commit", "amount": 2})["ok"])
        self.assertFalse(self.call("reserve", {"who": "tobin_vale", "op": "commit", "amount": 1})["ok"])

    def test_attack_spends_ap_and_enforces(self):
        self.new()
        self.call("initiative")      # RUL-28: AP is spent only during an exchange
        r = self.call("attack", {"attacker": "garrick_stone", "target": "thug", "weapon": "sword"})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["ap_spent"], 3)
        self.assertEqual(r["result"]["pool_breakdown"]["base"], 7)
        r2 = self.call("attack", {"attacker": "garrick_stone", "target": "thug", "weapon": "sword"})
        self.assertFalse(r2["ok"])  # 5 AP - 3 = 2 left, needs 3

    def test_guardian_cannot_afford_standard_attack_but_can_swat_or_sentinel(self):
        guardian = {"id": "g", "name": "Guardian", "template": "T1 veteran", "type": "Construct",
                    "weapons": [{"name": "swat", "base": 1, "kind": "Wound", "size": "Light"},
                                {"name": "slam", "base": 2, "kind": "Wound", "size": "Standard"}]}
        self.new(foes=[guardian])
        self.call("initiative")      # RUL-28: AP is spent only during an exchange
        self.assertFalse(self.call("attack", {"attacker": "g", "target": "garrick_stone", "weapon": "slam"})["ok"])
        self.assertTrue(self.call("attack", {"attacker": "g", "target": "garrick_stone", "weapon": "swat"})["ok"])
        r = self.call("attack", {"attacker": "g", "target": "garrick_stone", "weapon": "slam", "free": True})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["ap_spent"], 0)

    def test_multiple_attacks_raise_difficulty(self):
        self.new(foes=[{"id": "t", "name": "T", "template": "T1 mook"}])
        a = self.call("attack", {"attacker": "garrick_stone", "target": "t", "weapon": "knife"})
        b = self.call("attack", {"attacker": "garrick_stone", "target": "t", "weapon": "knife"})
        self.assertEqual(a["result"]["difficulty_breakdown"]["difficulty"] + 1, b["result"]["difficulty_breakdown"]["difficulty"])

    def test_next_round_restores_ap_and_reminds(self):
        self.new()
        self.call("attack", {"attacker": "garrick_stone", "target": "thug", "weapon": "sword"})
        for _ in range(3):
            r = self.call("next_round")
        self.assertEqual(r["result"]["round"], 3)
        self.assertIn("three rounds", r["result"]["reminder"])
        self.assertEqual(r["result"]["ap"]["garrick_stone"], 5)

    def test_same_seed_same_results(self):
        outs = []
        for _ in range(2):
            self.new()
            outs.append(self.call("check", {"who": "tobin_vale", "attribute": "Mind", "ability": "Lore", "difficulty": 2})["result"]["dice"])
        self.assertEqual(outs[0], outs[1])

    def test_player_safe_strips_scorpion(self):
        self.new()
        r = self.call("draw", {"who": "tobin_vale", "size": 1, "circle": 1, "place": "relic"})
        self.assertIn("scorpion", r["result"])
        safe = S.player_safe(r)
        self.assertNotIn("scorpion", safe["result"])

    def test_clock(self):
        self.new()
        self.call("clock", {"id": "disable", "op": "create", "size": 4})
        r = self.call("clock", {"id": "disable", "op": "advance", "outcome": "clean_success", "edges": 2})
        self.assertEqual(r["result"]["filled"], 3)
        r = self.call("clock", {"id": "disable", "op": "advance", "outcome": "success_with_complication"})
        self.assertTrue(r["result"]["full"])

    def test_willpower_and_aid_bonus_dice_consumed(self):
        self.new()
        self.call("willpower", {"who": "garrick_stone", "effect": "dice"})
        r = self.call("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 1})
        self.assertEqual(r["result"]["pool_breakdown"]["bonus_dice"], 2)
        r = self.call("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 1})
        self.assertEqual(r["result"]["pool_breakdown"]["bonus_dice"], 0)

    def test_initiative_players_first_on_tie_and_surprised_last(self):
        st = make_state(party=("garrick_stone",), foes=[{"id": "f", "name": "F", "template": "T1 mook"}])
        st["combatants"]["f"]["conditions"].append({"name": "Surprised", "round": 0})
        res = E.roll_initiative(E.RNG(2), st["combatants"], 1)
        self.assertEqual(res["order"][-1], "f")

    def test_unknown_tool(self):
        self.assertFalse(S.call("fireball", {}, state_path=self.path)["ok"])

    # ------------------------------------------------------------------ engine 0.26-playtest
    def _events(self):
        with open(os.path.join(self.tmp, "event_ledger.jsonl"), encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    def test_ap_not_spent_outside_exchange(self):
        """RUL-28 (2d): outside an initiative order, Aid and workings cost no AP."""
        self.new()
        r = self.call("aid", {"helper": "garrick_stone", "ally": "tobin_vale"})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["ap_spent"], 0)
        r = self.call("cast", {"caster": "tobin_vale", "kind": "working", "level": 1})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["ap_spent"], 0)
        st = S.load_state(self.path)
        for cid in ("garrick_stone", "tobin_vale"):
            self.assertEqual(st["combatants"][cid]["ap_left"], st["combatants"][cid]["ap_max"])
        self.call("initiative")
        r = self.call("aid", {"helper": "garrick_stone", "ally": "tobin_vale"})
        self.assertEqual(r["result"]["ap_spent"], 2)
        r = self.call("end_exchange")
        self.assertTrue(r["result"]["ended"])
        st = S.load_state(self.path)
        self.assertEqual(st["order"], [])
        self.assertEqual(st["combatants"]["garrick_stone"]["ap_left"], st["combatants"]["garrick_stone"]["ap_max"])

    def test_initiative_starts_at_round_1(self):
        """3.8 (2f): initiative sets round 1; the first next_round moves to round 2."""
        self.new()
        r = self.call("initiative")
        self.assertEqual(r["result"]["round"], 1)
        self.assertEqual(S.load_state(self.path)["round"], 1)
        self.assertEqual(self.call("next_round")["result"]["round"], 2)
        self.assertEqual(self.call("next_round")["result"]["round"], 3)

    def test_initiative_surprised_has_no_ap_in_round_1(self):
        self.new()
        self.call("condition", {"who": "thug", "name": "Surprised"})
        self.call("initiative")
        self.assertEqual(S.load_state(self.path)["combatants"]["thug"]["ap_left"], 0)

    def test_session_new_without_seed_draws_os_seed(self):
        """3.10 (2e): no seed -> a random seed from the OS, reported and recorded in the ledger."""
        r = self.call("session_new", {"party": ["tobin_vale"]})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["seed_source"], "os_random")
        self.assertIsInstance(r["result"]["seed"], int)
        self.assertEqual(S.load_state(self.path)["seed"], r["result"]["seed"])
        self.assertEqual(self._events()[-1]["seed"], r["result"]["seed"])
        seeds = {self.call("session_new", {"party": []})["result"]["seed"] for _ in range(3)}
        self.assertGreater(len(seeds), 1)
        r = self.call("session_new", {"seed": 9})
        self.assertEqual((r["result"]["seed"], r["result"]["seed_source"]), (9, "given"))

    def test_contest_returns_both_pools_and_logs_one_event(self):
        """RUL-31 (2g): both pools, winner, margin, tie flag; one ledger event."""
        self.new()
        before = len(self._events())
        r = self.call("contest", {"a": "tobin_vale", "a_attribute": "Mind", "a_ability": "Society",
                                  "b": "Inquisitor", "b_pool": 4, "defender": "b"})
        self.assertTrue(r["ok"], r)
        res = r["result"]
        for k in ("a", "b", "winner", "margin", "tie", "edges"):
            self.assertIn(k, res)
        self.assertEqual(res["b"]["pool_breakdown"]["total"], 4)
        sa, sb = res["a"]["roll"]["successes"], res["b"]["roll"]["successes"]
        self.assertEqual(res["margin"], abs(sa - sb))
        self.assertEqual(res["tie"], sa == sb)
        evs = self._events()
        self.assertEqual(len(evs), before + 1)
        self.assertEqual(len(evs[-1]["rolls"]), 2)

    def _forced_contest(self, a_dice, b_dice, defender="b"):
        st = make_state(party=("tobin_vale",))
        orig = E.roll_pool
        seq = iter([a_dice, b_dice])
        try:
            E.roll_pool = lambda r, pool, forced=None: orig(r, pool, forced=next(seq))
            return S.contest(st, "tobin_vale", "X", a_attribute="Mind", a_ability="Lore", b_pool=3, defender=defender, rng=E.RNG(1))
        finally:
            E.roll_pool = orig

    def test_contest_tie_goes_to_defender(self):
        res = self._forced_contest([8, 3, 4], [9, 2, 2], defender="b")
        self.assertEqual((res["tie"], res["winner_side"], res["edges"]), (True, "b", 0))
        res = self._forced_contest([8, 3, 4], [9, 2, 2], defender="a")
        self.assertEqual((res["tie"], res["winner_side"]), (True, "a"))

    def test_contest_margin_is_edges(self):
        res = self._forced_contest([8, 9, 10], [8, 2, 3])
        self.assertEqual((res["winner_side"], res["margin"], res["edges"], res["tie"]), ("a", 2, 2, False))

    def test_advance_logged_and_carried_over_within_its_campaign(self):
        """advance changes the rating, is logged, and only a session_new for the same campaign applies it."""
        r = self.call("session_new", {"seed": 5, "party": ["tobin_vale", "garrick_stone"], "campaign": "camp_a"})
        self.assertEqual(r["result"]["campaign"], "camp_a")
        self.assertFalse(self.call("advance", {"who": "kesa_orin", "ability": "Persuasion", "rating": 1, "reason": "x"})["ok"])
        r = self.call("advance", {"who": "garrick_stone", "ability": "Persuasion", "rating": 2, "reason": "S01 advancement"})
        self.assertTrue(r["ok"], r)
        self.assertEqual((r["result"]["from"], r["result"]["to"], r["result"]["carried_over"]), (0, 2, "camp_a"))
        ev = self._events()[-1]
        self.assertEqual((ev["tool"], ev["args"]["ability"], ev["args"]["rating"]), ("advance", "Persuasion", 2))
        self.assertEqual(S.load_state(self.path)["combatants"]["garrick_stone"]["abilities"]["Persuasion"], 2)
        self.assertFalse(self.call("advance", {"who": "garrick_stone", "ability": "Lore", "rating": 1})["ok"])   # reason required
        r = self.call("session_new", {"seed": 3, "party": ["garrick_stone", "tobin_vale"], "campaign": "camp_a"})
        self.assertEqual(r["result"]["advancements_applied"], {"garrick_stone": {"Persuasion": 2}})
        self.assertEqual(S.load_state(self.path)["combatants"]["garrick_stone"]["abilities"]["Persuasion"], 2)
        for args in ({"campaign": "camp_b"}, {}, {"campaign": "camp_a", "carry_over": False}):
            r = self.call("session_new", dict({"seed": 3, "party": ["garrick_stone"]}, **args))
            self.assertEqual(r["result"]["advancements_applied"], {}, args)
            self.assertEqual(S.load_state(self.path)["combatants"]["garrick_stone"]["abilities"].get("Persuasion", 0), 0, args)

    def test_advance_without_campaign_is_session_only(self):
        self.new()
        r = self.call("advance", {"who": "garrick_stone", "ability": "Persuasion", "rating": 2, "reason": "t"})
        self.assertFalse(r["result"]["carried_over"])
        self.assertFalse(os.path.exists(os.path.join(self.tmp, S.ADVANCEMENT_FILE)))

    def test_untagged_carry_over_file_is_refused(self):
        with open(os.path.join(self.tmp, S.ADVANCEMENT_FILE), "w", encoding="utf-8") as f:
            json.dump({"characters": {"kesa_orin": {"abilities": {"Persuasion": 1}}}}, f)
        r = self.call("session_new", {"seed": 4, "party": ["kesa_orin"], "campaign": "x"})
        self.assertFalse(r["ok"])
        self.assertFalse(os.path.exists(self.path))

    def test_advance_resolve_updates_willpower(self):
        self.new()
        st = S.load_state(self.path)
        g = st["combatants"]["garrick_stone"]
        old = g["abilities"].get("Resolve", 0)
        r = self.call("advance", {"who": "garrick_stone", "ability": "Resolve", "rating": old + 1, "reason": "t", "persist": False})
        g2 = S.load_state(self.path)["combatants"]["garrick_stone"]
        self.assertEqual(g2["willpower_max"], g["willpower_max"] + 1)
        self.assertNotIn("carried_over", r["result"])

    def test_carry_over_file_applies_without_editing_pregen(self):
        """Step 3: a carry-over file like the campaign's is applied by session_new; the pregen JSON is untouched."""
        pregen = os.path.join(S.CHAR_DIR, "kesa_orin.json")
        with open(pregen, encoding="utf-8") as f:
            raw = f.read()
        with open(os.path.join(self.tmp, S.ADVANCEMENT_FILE), "w", encoding="utf-8") as f:
            json.dump({"campaigns": {"quiet_vault_gm_playtest": {"characters": {"kesa_orin": {"abilities": {"Persuasion": 1}}}}},
                       "history": []}, f)
        r = self.call("session_new", {"seed": 4, "party": ["kesa_orin"]})            # a fresh playtest: no campaign id
        self.assertEqual(r["result"]["advancements_applied"], {})
        self.assertEqual(S.load_state(self.path)["combatants"]["kesa_orin"]["abilities"].get("Persuasion", 0), 0)
        r = self.call("session_new", {"seed": 4, "party": ["kesa_orin"], "campaign": "quiet_vault_gm_playtest"})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["advancements_applied"], {"kesa_orin": {"Persuasion": 1}})
        r = self.call("check", {"who": "kesa_orin", "attribute": "Soul", "ability": "Persuasion", "difficulty": 1})
        self.assertEqual(r["result"]["pool_breakdown"]["base"], json.loads(raw)["attributes"]["Soul"] + 1)
        self.assertEqual(r["result"]["pool_breakdown"]["extra"], 0)        # no extra_dice workaround needed
        with open(pregen, encoding="utf-8") as f:
            self.assertEqual(f.read(), raw)

    def test_bad_carry_over_file_stops_session_new(self):
        with open(os.path.join(self.tmp, S.ADVANCEMENT_FILE), "w", encoding="utf-8") as f:
            f.write("{not json")
        r = self.call("session_new", {"seed": 4, "party": ["kesa_orin"], "campaign": "x"})
        self.assertFalse(r["ok"])
        self.assertFalse(os.path.exists(self.path))

    def test_aid_lapses_at_end_of_exchange_and_scene(self):
        """RUL-32 (2h): Aid banked in an exchange lapses at its end; Aid banked outside lapses at the scene end."""
        self.new()
        self.call("initiative")
        self.call("aid", {"helper": "garrick_stone", "ally": "tobin_vale"})
        self.call("willpower", {"who": "tobin_vale", "effect": "dice"})
        self.assertEqual(S.load_state(self.path)["combatants"]["tobin_vale"]["bonus_dice"], 3)
        r = self.call("end_exchange")
        self.assertEqual(r["result"]["aid_lapsed"], {"tobin_vale": 1})
        self.assertEqual(S.load_state(self.path)["combatants"]["tobin_vale"]["bonus_dice"], 2)   # Willpower dice stay
        self.call("aid", {"helper": "garrick_stone", "ally": "tobin_vale"})                       # outside: scene scope
        self.call("initiative")
        self.call("end_exchange")
        self.assertEqual(S.load_state(self.path)["combatants"]["tobin_vale"]["bonus_dice"], 3)   # survives the exchange end
        r = self.call("scene_set", {"name": "Next"})
        self.assertEqual(r["result"]["aid_lapsed"], {"tobin_vale": 1})
        self.assertEqual(S.load_state(self.path)["combatants"]["tobin_vale"]["bonus_dice"], 2)

    def test_aid_used_then_nothing_lapses(self):
        self.new()
        self.call("aid", {"helper": "garrick_stone", "ally": "tobin_vale"})
        self.call("check", {"who": "tobin_vale", "attribute": "Mind", "ability": "Lore", "difficulty": 1})
        r = self.call("scene_set", {"name": "Next"})
        self.assertNotIn("aid_lapsed", r["result"])

    def test_clear_bonus(self):
        """3.6 (2h): GM correction clears banked dice and needs a reason."""
        self.new()
        self.call("aid", {"helper": "garrick_stone", "ally": "tobin_vale"})
        self.assertFalse(self.call("clear_bonus", {"who": "tobin_vale"})["ok"])
        r = self.call("clear_bonus", {"who": "tobin_vale", "reason": "GM: banked in error"})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["result"]["cleared"], 1)
        t = S.load_state(self.path)["combatants"]["tobin_vale"]
        self.assertEqual((t["bonus_dice"], t["aid_bank"]), (0, []))

    def test_add_combatant(self):
        """3.1 (2b): adds a foe mid-session; joins a running exchange; spec not copied to shared records."""
        self.new()
        self.call("initiative")
        spec = {"id": "inq", "name": "Inquisitor", "template": "T2 veteran", "roles": ["Leader"], "side": "npc"}
        r = self.call("add_combatant", {"spec": spec})
        self.assertTrue(r["ok"], r)
        self.assertTrue(r["result"]["joined_order"])
        st = S.load_state(self.path)
        self.assertEqual(st["combatants"]["inq"]["side"], "npc")
        self.assertEqual(st["order"][-1], "inq")
        self.assertEqual(st["log"][-1]["args"]["spec"]["redacted"], "GM-only spec")
        self.assertNotIn("template", st["log"][-1]["args"]["spec"])
        self.assertNotIn("template", self._events()[-1]["args"]["spec"])
        self.assertFalse(self.call("add_combatant", {"spec": spec})["ok"])           # duplicate id
        self.assertFalse(self.call("add_combatant", {"spec": {"id": "x"}})["ok"])    # incomplete spec
        self.assertIn("add_combatant", S.GM_ONLY_TOOLS)
        self.assertNotIn("inq", json.dumps(S.player_safe(r)))                         # result is withheld from players

    def test_archive_number_skips_moved_and_gm_side_folders(self):
        """A freed previous_N name is not reused, and a leftover GM-side previous_N is never overwritten."""
        from wyrdstar import ledger as L
        self.new()
        self.call("session_new", {"seed": 2})                     # archives the first session as previous_1
        P = L.paths(self.path)
        self.assertTrue(os.path.isdir(os.path.join(P["dir"], "previous_1")))
        shutil.rmtree(os.path.join(P["dir"], "previous_1"))       # moved away by hand
        os.makedirs(os.path.join(P["gm_dir"], "previous_2"))       # a GM-side folder left behind
        os.makedirs(os.path.join(P["dir"], "previous_3"))
        r = self.call("session_new", {"seed": 3})
        self.assertEqual(r["result"]["archived_previous_session_as"], "previous_4")

    def test_add_combatant_not_in_player_snapshots(self):
        from wyrdstar import export as X
        self.new(foes=[])
        self.call("add_combatant", {"spec": {"id": "inq", "name": "Inquisitor", "template": "T2 veteran", "notes": "secret-note"}})
        texts = X.snapshot_texts(S.load_state(self.path), [])
        for rel, text in texts.items():
            if rel.startswith("memory/mechanical_state/"):
                self.assertNotIn("T2 veteran", text, rel)
                self.assertNotIn("secret-note", text, rel)


class TestZeroSuccessRule(unittest.TestCase):
    """RUL-27 (2a): 0 successes is a Failure at every difficulty; odds match."""

    def test_zero_successes_fail_at_every_difficulty(self):
        for d in range(1, 6):
            r = E.resolve(E.RNG(1), 3, d, forced=[2, 3, 4])
            self.assertEqual(r["outcome"], "failure_with_consequence", d)
            self.assertFalse(r["succeeded"])
        r = E.resolve(E.RNG(1), 0, 1, forced=[9])          # chance die, no success
        self.assertEqual(r["outcome"], "failure_with_consequence")

    def test_one_success_short_is_still_a_near_miss(self):
        r = E.resolve(E.RNG(1), 3, 2, forced=[8, 3, 4])
        self.assertEqual(r["outcome"], "near_miss")

    def test_odds_match_rule(self):
        dist = E.success_distribution(4)
        o = E.odds(4, 1)
        self.assertEqual(o["outcomes"]["near_miss"], 0.0)
        self.assertAlmostEqual(o["outcomes"]["failure_with_consequence"], round(dist[0], 4), places=4)
        self.assertAlmostEqual(sum(o["outcomes"].values()), 1.0, places=3)
        o2 = E.odds(4, 2)
        self.assertAlmostEqual(o2["outcomes"]["near_miss"], round(dist[1], 4), places=4)
        self.assertAlmostEqual(o2["outcomes"]["failure_with_consequence"], round(dist[0], 4), places=4)
        self.assertEqual(E.odds(0, 1)["outcomes"]["near_miss"], 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
