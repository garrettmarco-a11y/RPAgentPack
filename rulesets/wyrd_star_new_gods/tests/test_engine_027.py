"""Engine 0.27-playtest: E1 Spent on commit, E2 contest odds, E3 odds table, E4 notes vs export, E5 Ability data and
marks_report, E7 scene_checkpoint, E8 belief_call. Rulings: RUL-39 to RUL-44 (rules/RULINGS.md)."""
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from wyrdstar import engine as E          # noqa: E402
from wyrdstar import ledger as L          # noqa: E402
from wyrdstar import session as S         # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.project = tempfile.mkdtemp()
        with open(os.path.join(self.project, "CORE_RULES.md"), "w", encoding="utf-8") as f:
            f.write("# stub\n")
        self.ms = os.path.join(self.project, "memory", "mechanical_state")
        os.makedirs(self.ms)
        os.makedirs(os.path.join(self.project, "memory", "gm_only"))
        self.state = os.path.join(self.ms, "session.json")
        self.P = L.paths(self.state)

    def tearDown(self):
        shutil.rmtree(self.project, ignore_errors=True)

    def call(self, tool, args=None):
        return S.call(tool, args or {}, state_path=self.state)

    def ok(self, tool, args=None):
        r = self.call(tool, args)
        self.assertTrue(r["ok"], r)
        return r["result"]

    def new(self, party=("mirelle_dask", "garrick_stone"), seed=5):
        return self.ok("session_new", {"name": "t027", "seed": seed, "party": list(party)})

    def load(self):
        return S.load_state(self.state)

    def events(self):
        return L.read_jsonl(self.P["event"])


# ----------------------------------------------------------------------------- E1
class TestSpentOnCommit(Base):
    def test_commit_leaving_zero_uncommitted_applies_spent(self):
        self.new()
        c = self.load()["combatants"]["mirelle_dask"]
        rmax = c["reserve_max"]
        half = rmax // 2
        self.ok("reserve", {"who": "mirelle_dask", "op": "spend", "amount": rmax - half})
        st = self.load()["combatants"]["mirelle_dask"]
        self.assertNotIn("Spent", E.condition_names(st))
        r = self.ok("reserve", {"who": "mirelle_dask", "op": "commit", "amount": half})
        self.assertIn("Spent", r["conditions"])              # RUL-44: 0 uncommitted reserve is Spent
        r = self.ok("reserve", {"who": "mirelle_dask", "op": "release", "amount": 1})
        self.assertNotIn("Spent", r["conditions"])

    def test_commit_leaving_reserve_does_not_apply_spent(self):
        self.new()
        r = self.ok("reserve", {"who": "mirelle_dask", "op": "commit", "amount": 1})
        self.assertNotIn("Spent", r["conditions"])


# ----------------------------------------------------------------------------- E2
def brute_successes(pool):
    """Exact distribution by enumerating every die face (small pools only)."""
    dist, n = {}, 10 ** pool
    for dice in itertools.product(range(1, 11), repeat=pool):
        r = E.roll_pool(None, pool, forced=list(dice))
        dist[r["successes"]] = dist.get(r["successes"], 0) + 1
    return {k: v / n for k, v in dist.items()}


class TestContestOdds(Base):
    def test_matches_brute_force(self):
        da, db = brute_successes(3), brute_successes(2)
        win = sum(pa * pb for sa, pa in da.items() for sb, pb in db.items() if sa > sb)
        tie = sum(pa * pb for sa, pa in da.items() for sb, pb in db.items() if sa == sb)
        r = self.ok("odds", {"pool_a": 3, "pool_b": 2})
        self.assertAlmostEqual(r["p_win"], round(win, 4), places=4)
        self.assertAlmostEqual(r["p_tie_defender_wins"], round(tie, 4), places=4)
        self.assertAlmostEqual(r["p_win"] + r["p_lose"] + r["p_tie_defender_wins"], 1.0, places=3)
        self.assertAlmostEqual(r["p_b_prevails"], round(1 - win, 4), places=4)

    def test_snag_chances_match_brute_force(self):
        for pool in (1, 2, 3):
            n = 10 ** pool
            snags = sum(1 for d in itertools.product(range(1, 11), repeat=pool) if E.roll_pool(None, pool, forced=list(d))["snag"])
            self.assertAlmostEqual(E.p_snag(pool), snags / n, places=9)
        r = self.ok("odds", {"pool_a": 2, "pool_b": 3})
        self.assertAlmostEqual(r["p_snag_a"], round(E.p_snag(2), 4))
        self.assertAlmostEqual(r["p_snag_b"], round(E.p_snag(3), 4))

    def test_symmetric_and_defender_flip(self):
        r = self.ok("odds", {"pool_a": 5, "pool_b": 5})
        self.assertAlmostEqual(r["p_win"], r["p_lose"], places=4)
        ra = self.ok("odds", {"pool_a": 4, "pool_b": 6, "defender": "a"})
        rb = self.ok("odds", {"pool_a": 4, "pool_b": 6, "defender": "b"})
        self.assertAlmostEqual(ra["p_a_prevails"], round(rb["p_win"] + rb["p_tie_defender_wins"], 4), places=3)

    def test_pool_alone_gives_every_difficulty(self):
        r = self.ok("odds", {"pool": 6})
        self.assertEqual(sorted(r["by_difficulty"]), ["1", "2", "3", "4", "5"])
        for d in range(1, 6):
            self.assertEqual(r["by_difficulty"][str(d)], E.odds(6, d))

    def test_single_odds_unchanged(self):
        self.assertEqual(self.ok("odds", {"pool": 5, "difficulty": 2})["p_success"], 0.4718)

    def test_bad_requests(self):
        self.assertFalse(self.call("odds", {"pool_a": 3})["ok"])
        self.assertFalse(self.call("odds", {})["ok"])
        self.assertFalse(self.call("odds", {"pool_a": 3, "pool_b": 3, "defender": "c"})["ok"])

    def test_odds_needs_no_session_and_writes_nothing(self):
        self.ok("odds", {"pool_a": 2, "pool_b": 2})
        self.assertFalse(os.path.exists(self.state))


# ----------------------------------------------------------------------------- E3
class TestOddsTable(unittest.TestCase):
    def test_table_on_disk_matches_engine(self):
        import make_odds_table as M
        with open(M.OUT, encoding="utf-8") as f:
            have = f.read()
        self.assertEqual(have, M.build(), "ODDS_TABLE.md is stale: run tools/make_odds_table.py")

    def test_cells_match_odds_tool(self):
        import make_odds_table as M
        lines = M.build().splitlines()
        rows = {}
        for ln in lines:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if len(cells) == 22 and cells[0].isdigit():
                rows[int(cells[0])] = cells
        self.assertEqual(sorted(rows), list(range(1, 16)))
        for pool in (1, 7, 15):
            cells = rows[pool]
            o1 = S.call("odds", {"pool": pool, "difficulty": 1})["result"]
            self.assertEqual(cells[1], "%.1f" % (100 * o1["p_snag"]))
            for d in range(1, 6):
                o = S.call("odds", {"pool": pool, "difficulty": d})["result"]
                base = 2 + 4 * (d - 1)
                self.assertEqual(cells[base], "%.1f" % (100 * o["p_success"]))
                self.assertEqual(cells[base + 1], "%.1f" % (100 * o["outcomes"]["clean_success"]))
                self.assertEqual(cells[base + 2], "%.1f" % (100 * o["outcomes"]["near_miss"]))
                self.assertEqual(cells[base + 3], "%.1f" % (100 * o["outcomes"]["failure_with_consequence"]))
        grid = [ln for ln in lines if ln.startswith("| 7 |") and "/" in ln][0]
        cells = [c.strip() for c in grid.strip("|").split("|")]
        c = S.call("odds", {"pool_a": 7, "pool_b": 4})["result"]
        self.assertEqual(cells[4], "%.1f / %.1f" % (100 * c["p_win"], 100 * c["p_tie_defender_wins"]))

    def test_check_mode(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_odds_table.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


# ----------------------------------------------------------------------------- E4, E7
class TestExportAndNotes(Base):
    def test_note_after_export_needs_no_reexport(self):
        self.new()
        self.ok("mechanics_export")
        n = self.ok("note", {"text": "a playtest note"})
        self.assertFalse(n["reexport_needed"])
        v = self.ok("verify_state")
        self.assertTrue(v["ok"] and v["snapshots"]["ok"], v)
        se = v["since_last_export"]
        self.assertEqual((se["events_after"], se["mechanical_events_after"], se["non_mechanical_events_after"]), (1, 0, 1))
        self.assertFalse(se["reexport_needed"])

    def test_mechanical_call_after_export_needs_reexport(self):
        self.new()
        self.ok("mechanics_export")
        self.ok("willpower_regain", {"who": "garrick_stone"})
        v = self.ok("verify_state")
        self.assertFalse(v["snapshots"]["ok"])
        self.assertEqual(v["since_last_export"]["mechanical_events_after"], 1)
        self.assertTrue(v["since_last_export"]["reexport_needed"])

    def test_scene_checkpoint(self):
        self.new()
        self.ok("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 2})
        before = len(self.events())
        r = self.ok("scene_checkpoint")
        self.assertTrue(r["checkpoint_ok"], r)
        self.assertTrue(r["saved"] and r["verified"])
        ev = self.events()
        self.assertEqual(len(ev), before + 1)                   # the export is one event; the verify is read-only
        self.assertEqual(ev[-1]["tool"], "mechanics_export")
        self.assertEqual(r["event_ledger"], len(ev))
        v = self.ok("verify_state")
        self.assertTrue(v["ok"] and v["snapshots"]["ok"])
        self.assertEqual(v["since_last_export"]["events_after"], 0)

    def test_scene_checkpoint_stops_on_inconsistent_state(self):
        self.new()
        st = self.load()
        st["attention"] = 5                                       # edited outside the engine
        with open(self.state, "w", encoding="utf-8") as f:
            json.dump(st, f)
        r = self.call("scene_checkpoint")
        self.assertFalse(r["ok"])
        self.assertEqual(r["code"], "STATE_INCONSISTENT")
        self.assertIn("export failed", r["checkpoint"])


# ----------------------------------------------------------------------------- E5
class TestAbilityDataAndMarks(Base):
    def test_events_record_attribute_and_ability(self):
        self.new()
        self.ok("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 2})
        self.ok("cast", {"caster": "mirelle_dask", "kind": "working", "level": 1})
        self.ok("contest", {"a": "mirelle_dask", "a_attribute": "Soul", "a_ability": "Persuasion", "b": "the Inquisitor", "b_pool": 5})
        ev = {e["tool"]: e for e in self.events() if e.get("kind") == "call"}
        t = ev["check"]["tests"][0]
        self.assertEqual((t["who"], t["attribute"], t["ability"]), ("garrick_stone", "Body", "Melee"))
        t = ev["cast"]["tests"][0]
        self.assertEqual((t["who"], t["attribute"], t["ability"]), ("mirelle_dask", "Soul", "Working"))
        a, b = ev["contest"]["tests"]
        self.assertEqual((a["who"], a["attribute"], a["ability"], a["contest"]), ("mirelle_dask", "Soul", "Persuasion", True))
        self.assertEqual(a["difficulty"], ev["contest"]["rolls"][1]["successes"])  # RUL-40: opponent's successes
        self.assertIsNone(b["who"])
        self.assertIsNone(b["rating"])

    def test_mark_rules(self):
        m = S._mark_for
        base = {"rating": 2, "difficulty": 2}
        self.assertEqual(m(dict(base, successes=2, margin=0, outcome="success_with_complication"))["mark"], "Success")
        self.assertEqual(m(dict(base, successes=1, margin=-1, outcome="near_miss"))["mark"], "Failure")   # RUL-29
        self.assertEqual(m(dict(base, successes=0, margin=-2, outcome="failure_with_consequence"))["mark"], "Failure")
        self.assertIsNone(m({"rating": 3, "difficulty": 2, "successes": 3, "margin": 1})["mark"])           # not challenging
        self.assertEqual(m({"rating": 0, "difficulty": 1, "successes": 1, "margin": 0})["mark"], "Success")
        c = {"rating": 1, "contest": True}
        self.assertEqual(m(dict(c, difficulty=2, won=True))["mark"], "Success")
        self.assertEqual(m(dict(c, difficulty=2, won=False))["mark"], "Failure")
        self.assertEqual(m(dict(c, difficulty=2, won=False, tie=True))["mark"], "Failure")                 # tie lost
        self.assertIsNone(m(dict(c, difficulty=0, won=True))["mark"])                                     # 0 successes
        self.assertIsNone(m({"rating": 3, "contest": True, "difficulty": 2, "won": True})["mark"])           # not challenging
        self.assertIsNone(m({"rating": None, "difficulty": 2})["mark"])

    def test_marks_report_tallies_and_qualifies(self):
        self.new()
        st = self.load()
        r0 = st["combatants"]["mirelle_dask"]["abilities"].get("Empathy", 0)
        self.assertEqual(r0, 0)
        def ev(tool, tests):
            L.append(self.P["event"], {"kind": "call", "call": 90, "tool": tool, "args": {}, "rolls": [], "tests": tests})
        t = {"who": "mirelle_dask", "name": "Mirelle Dask", "attribute": "Soul", "ability": "Empathy", "rating": 0}
        ev("check", [dict(t, difficulty=2, successes=3, margin=1, outcome="clean_success")])
        r = S.marks_report(st, who="Mirelle", _state_path=self.state)
        e = r["characters"]["mirelle_dask"]["Empathy"]
        self.assertEqual((e["successes"], e["failures"], e["needed_to_rise"], e["qualifies_to_rise"]), (1, 0, 2, False))
        ev("contest", [dict(t, contest=True, difficulty=2, successes=1, won=False, tie=False),
                       {"who": None, "name": "NPC", "attribute": "", "ability": "", "rating": None, "successes": 2, "contest": True}])
        r = S.marks_report(st, _state_path=self.state)
        e = r["characters"]["mirelle_dask"]["Empathy"]
        self.assertEqual((e["successes"], e["failures"], e["qualifies_to_rise"]), (1, 1, True))           # RUL-30
        self.assertEqual(len(e["tests"]), 2)
        self.assertNotIn(None, r["characters"])

    def test_marks_report_is_read_only_and_counts_legacy(self):
        self.new()
        L.append(self.P["event"], {"kind": "call", "call": 1, "tool": "check", "args": {}, "rolls": []})   # pre-0.27 shape
        n = len(self.events())
        r = S.marks_report(self.load(), _state_path=self.state)
        self.assertEqual(r["events_without_ability_data"], 1)
        self.assertEqual(len(self.events()), n)

    def test_marks_report_tool_after_real_rolls(self):
        self.new()
        self.ok("check", {"who": "garrick_stone", "attribute": "Body", "ability": "Melee", "difficulty": 5})
        n = len(self.events())
        r = self.ok("marks_report", {"who": "garrick_stone"})
        self.assertEqual(len(self.events()), n)                                   # read-only: no ledger event
        melee = r["characters"]["garrick_stone"]["Melee"]
        self.assertEqual(melee["tests"][0]["difficulty"], 5)
        self.assertIn(melee["tests"][0]["mark"], ("Success", "Failure"))


class TestAttackAndManeuverTests(Base):
    """Post-0.27 cleanup (CHG-045): attack and maneuver events record `tests` like check does."""
    def setUp(self):
        super().setUp()
        self.ok("session_new", {"name": "t027c", "seed": 9, "party": ["garrick_stone", "mirelle_dask"],
                                "foes": [{"id": "g", "name": "Guardian", "template": "T1 veteran", "type": "Construct"}]})

    def last(self, tool):
        return [e for e in self.events() if e.get("tool") == tool][-1]

    def test_attack_records_attribute_ability_rating(self):
        st = self.load()["combatants"]["garrick_stone"]
        w = st["weapons"][0]
        res = self.ok("attack", {"attacker": "garrick_stone", "target": "g"})
        t = self.last("attack")["tests"]
        self.assertEqual(len(t), 1)
        t = t[0]
        self.assertEqual((t["who"], t["attribute"], t["ability"]), ("garrick_stone", "Body", w["ability"]))
        self.assertEqual(t["rating"], st["abilities"].get(w["ability"], 0))
        self.assertEqual((t["difficulty"], t["outcome"], t["successes"]),
                         (res["roll"]["difficulty"], res["roll"]["outcome"], res["roll"]["successes"]))

    def test_foe_attack_has_no_rating_and_no_mark(self):
        self.ok("attack", {"attacker": "g", "target": "garrick_stone", "free": True})
        t = self.last("attack")["tests"][0]
        self.assertEqual(t["who"], "g")
        self.assertIsNone(t["rating"])
        r = self.ok("marks_report")
        self.assertNotIn("g", r["characters"])

    def test_maneuver_records_and_reports(self):
        res = self.ok("maneuver", {"actor": "garrick_stone", "target": "g", "attribute": "Body", "ability": "Brawl"})
        t = self.last("maneuver")["tests"][0]
        self.assertEqual((t["who"], t["attribute"], t["ability"]), ("garrick_stone", "Body", "Brawl"))
        self.assertEqual(t["difficulty"], res["roll"]["difficulty"])
        self.assertEqual(t["outcome"], res["roll"]["outcome"])
        r = self.ok("marks_report", {"who": "garrick_stone"})
        tests = r["characters"]["garrick_stone"]["Brawl"]["tests"]
        self.assertEqual(tests[-1]["tool"], "maneuver")
        self.assertEqual(r["events_without_ability_data"], 0)


class TestCarryAccessAndSpells(Base):
    """CHG-049: the carry-over file can hold Access and extra spells, applied only for its campaign."""
    def write_adv(self, entry):
        data = {"campaigns": {"camp": {"characters": {"mirelle_dask": entry}}}, "history": []}
        with open(os.path.join(self.ms, "character_advancement.json"), "w", encoding="utf-8") as f:
            json.dump(data, f)

    def sheet(self):
        return S.load_character("mirelle_dask")

    def test_campaign_session_gets_access_and_spells(self):
        base = self.sheet()
        extra = [s for s in E.TABLES["spells"] if s not in base["spells"]][0]
        self.write_adv({"abilities": {"Working": 3}, "access": base["access"] + 1, "spells_added": [extra, base["spells"][0]]})
        r = self.ok("session_new", {"name": "c", "seed": 1, "party": ["mirelle_dask"], "campaign": "camp"})
        self.assertEqual(r["advancements_applied"]["mirelle_dask"],
                         {"Working": 3, "access": base["access"] + 1, "spells_added": [extra]})   # a known spell is not doubled
        c = self.load()["combatants"]["mirelle_dask"]
        self.assertEqual(c["access"], base["access"] + 1)
        self.assertEqual(c["spells"], base["spells"] + [extra])
        self.assertEqual(c["abilities"]["Working"], 3)
        self.assertEqual(self.events()[-1]["advancements_applied"], r["advancements_applied"])

    def test_no_campaign_loads_pregen_unchanged(self):
        base = self.sheet()
        self.write_adv({"access": 5, "spells_added": ["Mend"]})
        r = self.ok("session_new", {"name": "c", "seed": 1, "party": ["mirelle_dask"]})
        self.assertEqual(r["advancements_applied"], {})
        c = self.load()["combatants"]["mirelle_dask"]
        self.assertEqual((c["access"], c["spells"]), (base["access"], base["spells"]))

    def test_unknown_spell_or_bad_access_refused_and_nothing_changes(self):
        self.ok("session_new", {"name": "first", "seed": 1, "party": ["mirelle_dask"]})
        self.write_adv({})
        before = os.listdir(self.ms)
        for entry in ({"spells_added": ["No Such Spell"]}, {"access": 9}, {"access": True}, {"spells_added": "Mend"}):
            self.write_adv(entry)
            r = self.call("session_new", {"name": "c", "seed": 1, "party": ["mirelle_dask"], "campaign": "camp"})
            self.assertFalse(r["ok"], entry)
            self.assertIn("Nothing was changed", r["error"])
            self.assertEqual(sorted(os.listdir(self.ms)), sorted(before))
            self.assertEqual(self.load()["name"], "first")


# ----------------------------------------------------------------------------- E8
class TestBeliefCall(Base):
    def test_call_banks_one_die_and_refuses_repeat(self):
        self.new()
        r = self.ok("belief_call", {"who": "mirelle_dask", "belief": "my word"})
        self.assertTrue(r["belief"].startswith("I keep my word"))
        self.assertEqual(r["bonus_dice"], 1)
        bad = self.call("belief_call", {"who": "mirelle_dask", "belief": "1"})   # the same Belief by number
        self.assertFalse(bad["ok"])
        self.assertIn("BELIEF_ALREADY_CALLED", bad["error"])
        r = self.ok("belief_call", {"who": "mirelle_dask", "belief": "No power is free."})
        self.assertEqual(r["bonus_dice"], 2)
        self.assertEqual(len(r["called_this_session"]), 2)

    def test_die_is_used_by_next_roll(self):
        self.new()
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "3"})
        r = self.ok("check", {"who": "mirelle_dask", "attribute": "Soul", "ability": "Persuasion", "difficulty": 2})
        self.assertEqual(r["pool_breakdown"]["bonus_dice"], 1)
        r = self.ok("check", {"who": "mirelle_dask", "attribute": "Soul", "ability": "Persuasion", "difficulty": 2})
        self.assertEqual(r["pool_breakdown"]["bonus_dice"], 0)

    def test_unknown_ambiguous_and_non_pc(self):
        self.new()
        self.assertFalse(self.call("belief_call", {"who": "mirelle_dask", "belief": "dragons"})["ok"])
        self.assertFalse(self.call("belief_call", {"who": "mirelle_dask", "belief": "o"})["ok"])          # ambiguous
        self.assertFalse(self.call("belief_call", {"who": "mirelle_dask", "belief": ""})["ok"])

    def test_new_session_resets_calls(self):
        self.new()
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})
        self.new(seed=6)
        self.ok("belief_call", {"who": "mirelle_dask", "belief": "1"})

    def test_pre_027_session_reads_beliefs_from_character_file(self):
        self.new()
        st = self.load()
        st["combatants"]["mirelle_dask"].pop("beliefs")
        r = S.belief_call(st, who="mirelle_dask", belief="sibling")
        self.assertEqual(r["belief"], "My sibling is alive.")


# ----------------------------------------------------------------------------- roles
class TestPartyFromSealedChoice(Base):
    """CHG-059: session_new takes the party from a sealed_choice made in the current session."""
    SIX = ["tobin_vale", "kesa_orin", "garrick_stone", "wren_tallow", "brother_halloran", "mirelle_dask"]

    def init(self, options, rid="qv3-init-party"):
        self.ok("session_new", {"name": "init", "seed": 7, "party": self.SIX, "campaign": "camp"})
        return self.ok("sealed_choice", {"roll_id": rid, "options": options})

    def files(self):
        out = {}
        for root, _, names in os.walk(self.project):
            for n in names:
                path = os.path.join(root, n)
                with open(path, "rb") as f:
                    out[os.path.relpath(path, self.project)] = f.read()
        return out

    def refused(self, args):
        before = self.files()
        r = self.call("session_new", args)
        self.assertFalse(r["ok"], r)
        self.assertIn("Nothing was changed", r["error"])
        self.assertEqual(self.files(), before)            # no archive, no new session, nothing written
        return r["error"]

    def test_party_from_choice_with_short_names(self):
        ch = self.init(["garrick+halloran+mirelle+wren", "tobin+kesa+garrick+wren", "kesa+halloran+mirelle+tobin"])
        sealed = L.read_jsonl(self.P["sealed"])[-1]
        r = self.ok("session_new", {"name": "S01", "seed": 8, "party_from_sealed_choice": "qv3-init-party", "campaign": "camp"})
        short = {"tobin": "tobin_vale", "kesa": "kesa_orin", "garrick": "garrick_stone", "wren": "wren_tallow",
                 "halloran": "brother_halloran", "mirelle": "mirelle_dask"}
        want = [short[t] for t in ch["chosen"].split("+")]
        self.assertEqual(r["party"], want)
        self.assertEqual(sorted(self.load()["combatants"]), sorted(want))
        src = r["party_source"]
        self.assertEqual((src["roll_id"], src["sealed_ref"], src["entry_hash"]), ("qv3-init-party", sealed["seq"], sealed["hash"]))
        self.assertEqual(src["archived_with"], r["archived_previous_session_as"])
        moved = os.path.join(self.P["gm_dir"], src["archived_with"], "sealed_ledger.jsonl")
        self.assertEqual(L.read_jsonl(moved)[-1]["hash"], src["entry_hash"])          # the link points at the archived entry
        ev = self.events()[0]
        self.assertEqual(ev["kind"], "session_new")
        self.assertEqual(ev["party_source"], src)
        self.assertTrue(self.ok("verify_state")["ok"])

    def test_full_ids_work(self):
        self.init(["garrick_stone+wren_tallow", "tobin_vale+kesa_orin"])
        r = self.ok("session_new", {"name": "S01", "seed": 8, "party_from_sealed_choice": "qv3-init-party"})
        self.assertIn(r["party"], (["garrick_stone", "wren_tallow"], ["tobin_vale", "kesa_orin"]))

    def test_refused_with_party_too(self):
        self.init(["garrick+wren", "tobin+kesa"])
        self.assertIn("not both", self.refused({"name": "S01", "party": ["tobin_vale"], "party_from_sealed_choice": "qv3-init-party"}))

    def test_refused_unknown_roll_id(self):
        self.init(["garrick+wren", "tobin+kesa"])
        self.assertIn("no sealed roll", self.refused({"name": "S01", "party_from_sealed_choice": "qv3-nope"}))

    def test_refused_without_sealed_ledger(self):
        self.ok("session_new", {"name": "init", "seed": 7, "party": ["wren_tallow"]})
        self.assertIn("no sealed ledger", self.refused({"name": "S01", "party_from_sealed_choice": "qv3-init-party"}))

    def test_non_party_label_refused_without_echo(self):
        self.init(["A1 desperate villagers", "A2 court-trained rebels"], rid="qv3-init-A-camp")
        err = self.refused({"name": "S01", "party_from_sealed_choice": "qv3-init-A-camp"})
        self.assertIn("not a party label", err)
        self.assertNotIn("villagers", err)
        self.assertNotIn("rebels", err)

    def test_repeat_or_ambiguous_part_refused(self):
        self.init(["wren+wren_tallow", "garrick+garrick"])
        self.refused({"name": "S01", "party_from_sealed_choice": "qv3-init-party"})

    def test_tampered_sealed_ledger_refused(self):
        self.init(["garrick+wren", "tobin+kesa"])
        with open(self.P["sealed"], encoding="utf-8") as f:
            lines = f.read().splitlines()
        e = json.loads(lines[-1])
        e["chosen"] = "garrick+wren" if e["chosen"] != "garrick+wren" else "tobin+kesa"
        lines[-1] = json.dumps(e)
        with open(self.P["sealed"], "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        self.assertIn("FAILED VERIFICATION", self.refused({"name": "S01", "party_from_sealed_choice": "qv3-init-party"}))

    def test_player_role_refuses_parameter(self):
        self.assertIsNone(S.gm_only_arg_refusal("session_new", {"party": ["wren_tallow"]}))
        self.assertFalse(S.gm_only_arg_refusal("session_new", {"party_from_sealed_choice": "x"})["ok"])
        self.init(["garrick+wren", "tobin+kesa"])
        env = dict(os.environ, WYRDSTAR_ROLE="player", WYRDSTAR_STATE=self.state)
        call = json.dumps({"name": "session_new", "input": {"name": "S01", "party_from_sealed_choice": "qv3-init-party"}})
        before = self.files()
        out = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "run_tool.py"), call],
                             capture_output=True, text=True, env=env, check=True)
        r = json.loads(out.stdout)
        self.assertFalse(r["ok"])
        self.assertIn("GM-only tool: session_new", r["error"])              # the whole tool is GM-only since CHG-064
        self.assertEqual(self.files(), before)


class TestToolCounts(unittest.TestCase):
    def test_counts_by_role(self):
        with open(os.path.join(ROOT, "tools", "tool_definitions.json"), encoding="utf-8") as f:
            names = [d["name"] for d in json.load(f)]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), set(S.TOOLS))
        self.assertEqual(len(names), 41)
        self.assertEqual(sorted(n for n in names if n not in S.GM_ONLY_TOOLS),
                         ["marks_report", "note", "odds", "session_state", "verify_state"])   # CHG-064: PLAYER_AGENT.md
        self.assertEqual(set(names), set(S.GM_ONLY_TOOLS) | set(S.PLAYER_TOOLS))
        for gm in ("check", "session_new", "recover_state", "apply_harm", "belief_call", "scene_checkpoint", "draw", "session_break"):
            self.assertIn(gm, S.GM_ONLY_TOOLS)


class TestPlayerGateAndNames(Base):
    """CHG-064: the player role gets five tools in both entry points; rolls must name a real Attribute and Ability."""

    def run_player(self, name, args):
        env = dict(os.environ, WYRDSTAR_ROLE="player", WYRDSTAR_STATE=self.state)
        out = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "run_tool.py"),
                              json.dumps({"name": name, "input": args})], capture_output=True, text=True, env=env, check=True)
        return json.loads(out.stdout)

    def test_run_tool_player_gate(self):
        self.ok("session_new", {"name": "t", "seed": 3, "party": ["wren_tallow"]})
        before = self.events()
        for name, args in (("check", {"who": "wren_tallow", "attribute": "Mind", "ability": "Awareness", "difficulty": 2}),
                           ("session_new", {"name": "x", "party": ["wren_tallow"]}), ("recover_state", {}),
                           ("apply_harm", {"who": "wren_tallow", "severity": "bruise"}), ("sealed_choice", {"roll_id": "r", "options": ["a", "b"]})):
            r = self.run_player(name, args)
            self.assertFalse(r["ok"], name)
            self.assertIn("GM-only tool: " + name, r["error"])
        self.assertEqual(self.events(), before)                               # nothing was written
        self.assertTrue(self.run_player("session_state", {})["ok"])
        self.assertTrue(self.run_player("odds", {"pool": 4, "difficulty": 2})["ok"])
        self.assertTrue(self.run_player("note", {"text": "player note"})["ok"])

    def test_unknown_attribute_or_ability_refused(self):
        self.ok("session_new", {"name": "t", "seed": 3, "party": ["wren_tallow", "tobin_vale"]})
        before = (self.load(), self.events())
        for args in ({"attribute": "Wits", "ability": "Awareness"}, {"attribute": "mind", "ability": "Awareness"},
                     {"attribute": "Mind", "ability": "Awarness"}):
            r = self.call("check", dict(args, who="wren_tallow", difficulty=2))
            self.assertFalse(r["ok"])
            self.assertIn("Unknown", r["error"])
            self.assertIn("Nothing was changed", r["error"])
        r = self.call("contest", {"a": "wren_tallow", "a_attribute": "Wits", "a_ability": "Awareness", "b": "guard", "b_pool": 3})
        self.assertFalse(r["ok"])
        self.assertIn("Unknown attribute", r["error"])
        self.assertEqual((self.load(), self.events()), before)
        self.assertTrue(self.call("check", {"who": "wren_tallow", "attribute": "Mind", "ability": "Awareness", "difficulty": 2})["ok"])


if __name__ == "__main__":
    unittest.main()
