#!/usr/bin/env python3
"""Monte Carlo exchange simulator built on the real engine (not a copy of the rules).

Usage:
  python sim/run_sim.py                      # runs the built-in Quiet Vault encounters
  python sim/run_sim.py matchups.json -n 500 # custom matchups

matchups.json: [{"name": "...", "party": ["garrick_stone", ...], "foes": [ {foe spec}, ... ]}, ...]

The policy is deliberately simple (attack the weakest enemy, Aid, cast cheap workings). It measures how long
exchanges run and how often the party wins, which are the numbers the Three Rounds guideline depends on.
"""
import argparse
import json
import os
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from wyrdstar import engine as E   # noqa: E402
from wyrdstar import session as S  # noqa: E402

PARTY4 = ["garrick_stone", "wren_tallow", "kesa_orin", "tobin_vale"]

DEFAULT_MATCHUPS = [
    {"name": "Scene 1: scavenger crew (T1 mook + Thug, group)", "party": PARTY4,
     "foes": [{"id": "crew", "name": "Scavenger crew", "template": "T1 mook", "roles": ["Thug"], "group": True}]},
    {"name": "Scene 2: damaged guardian (T1 veteran + Construct)", "party": PARTY4,
     "foes": [{"id": "guardian", "name": "Guardian", "template": "T1 veteran", "type": "Construct", "weapons": [{"name": "swat", "base": 1, "kind": "Wound", "size": "Light"}, {"name": "slam", "base": 2, "kind": "Wound", "size": "Standard"}]}]},
    {"name": "Scene 5: rival caster + crew", "party": PARTY4,
     "foes": [{"id": "rival", "name": "Rival", "template": "T1 veteran", "roles": ["Caster"]},
              {"id": "crew", "name": "Crew", "template": "T1 mook", "roles": ["Thug"], "group": True}]},
    {"name": "Scene 5 with veil hunter", "party": PARTY4,
     "foes": [{"id": "rival", "name": "Rival", "template": "T1 veteran", "roles": ["Caster"]},
              {"id": "crew", "name": "Crew", "template": "T1 mook", "roles": ["Thug"], "group": True},
              {"id": "hunter", "name": "Veil hunter", "template": "T2 veteran", "roles": ["Skirmisher", "Leader"]}]},
    {"name": "Yisha splinter alone", "party": PARTY4,
     "foes": [{"id": "splinter", "name": "Splinter", "template": "T1 mook", "type": "Demon", "roles": ["Thug"]}]},
    {"name": "Solo master (T3) vs party of 4", "party": PARTY4,
     "foes": [{"id": "master", "name": "Master", "template": "T3 master", "overrides": {"health": 15, "ap": 6}}]},
]


def alive(state, side):
    return [c for c in state["combatants"].values() if c["side"] == side and not E.is_out(c)]


def weakest(cs):
    return min(cs, key=lambda c: (E.unmarked(c), c["defense"]))


def act_pc(state, rng, c, log):
    foes = alive(state, "foe")
    if not foes:
        return
    kit = c.get("kit")
    if kit == "Wizard":
        ally = max((a for a in alive(state, "party") if a["id"] != c["id"]), key=lambda a: a["ap_max"], default=None)
        if ally and c["ap_left"] >= 2:
            S.aid(state, c["id"], ally["id"])
    if kit == "Sorcerer":
        while c["ap_left"] >= 2 and c["reserve"] - c["reserve_committed"] >= 2 and alive(state, "foe"):
            t = weakest(alive(state, "foe"))
            S.cast(state, c["id"], target=t["id"], kind="working", level=1, harm_kind="Wound", rng=rng)
    weapons = [w for w in c["weapons"]]
    best = max(weapons, key=lambda w: w["base"])
    while alive(state, "foe"):
        w = best if c["ap_left"] >= E.TABLES["weapon_ap"][best["size"]] else min(weapons, key=lambda w: E.TABLES["weapon_ap"][w["size"]])
        if c["ap_left"] < E.TABLES["weapon_ap"][w["size"]]:
            break
        if "Blinded" in E.condition_names(c) and w["ability"] == "Ranged":
            break
        t = weakest(alive(state, "foe"))
        S.attack(state, c["id"], t["id"], w["name"], rng=rng)


def act_foe(state, rng, c):
    while alive(state, "party") and not E.is_out(c):
        afford = [w for w in c["weapons"] if E.TABLES["weapon_ap"][w["size"]] <= c["ap_left"]]
        if not afford:
            break
        w = max(afford, key=lambda w: w["base"])
        t = weakest(alive(state, "party"))
        S.attack(state, c["id"], t["id"], w["name"], rng=rng)


def fight(matchup, seed, max_rounds=10):
    st = S.session_new(None, name="sim", seed=seed, party=matchup["party"], foes=matchup["foes"])["_new_state"]
    rng = E.RNG(seed)
    S.initiative(st, rng=rng)
    rounds = 0
    while alive(st, "party") and alive(st, "foe") and rounds < max_rounds:
        S.next_round(st)
        rounds += 1
        for cid in list(st["order"]):
            c = st["combatants"][cid]
            if E.is_out(c):
                continue
            if c["kind"] == "pc":
                act_pc(st, rng, c, None)
            else:
                act_foe(st, rng, c)
            if not alive(st, "party") or not alive(st, "foe"):
                break
    party_out = sum(1 for c in st["combatants"].values() if c["side"] == "party" and E.is_out(c))
    dying = sum(1 for c in st["combatants"].values() if c["side"] == "party" and E.is_dying(c))
    win = not alive(st, "foe")
    return {"rounds": rounds, "win": win, "party_out": party_out, "dying": dying, "timeout": bool(rounds >= max_rounds and alive(st, "foe") and alive(st, "party"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("matchups", nargs="?")
    ap.add_argument("-n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1000)
    a = ap.parse_args()
    if a.matchups:
        with open(a.matchups, encoding="utf-8") as f:
            matchups = json.load(f)
    else:
        matchups = DEFAULT_MATCHUPS
    print("%-52s %7s %7s %7s %7s %7s %7s" % ("Matchup (n=%d)" % a.n, "win%", "avg_rd", "<=3rd%", "out/PC", "dying%", "timeout%"))
    for m in matchups:
        res = [fight(m, a.seed + i) for i in range(a.n)]
        rounds = [r["rounds"] for r in res]
        print("%-52s %6.0f%% %7.2f %6.0f%% %7.2f %6.0f%% %7.0f%%" % (
            m["name"][:52], 100 * sum(r["win"] for r in res) / a.n, statistics.mean(rounds),
            100 * sum(1 for r in res if r["win"] and r["rounds"] <= 3) / a.n,
            statistics.mean(r["party_out"] for r in res), 100 * sum(1 for r in res if r["dying"]) / a.n,
            100 * sum(1 for r in res if r["timeout"]) / a.n))


if __name__ == "__main__":
    main()
