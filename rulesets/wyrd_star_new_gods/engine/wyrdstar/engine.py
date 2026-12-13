"""Wyrd Star rules engine (Era of the New Gods module, Tier 1 quick-start scope).

Pure standard library. Every function is deterministic given the RNG state, returns
JSON-serializable dicts, and never prints. Agents call these through `dispatch.py`.

Rules source: Rules Draft v0.25 and the Quick Start (playtest draft 1). Where the rules were
ambiguous, the choice made here is recorded in rules/RULINGS.md (look for `RULING:` comments).
"""
from __future__ import annotations

import json
import os
import random
from math import comb
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "rules_tables.json"), encoding="utf-8") as _f:
    TABLES: Dict[str, Any] = json.load(_f)

DIFFICULTY_NAMES = {int(k): v for k, v in TABLES["difficulty_names"].items()}
KIND_ORDER = {"": 0, "B": 1, "W": 2, "S": 3}
KIND_CODE = {"Bruise": "B", "Wound": "W", "Severe": "S"}
CODE_KIND = {v: k for k, v in KIND_CODE.items()}


# ----------------------------------------------------------------------------- RNG
class RNG:
    """Seeded d10 source whose state can be saved and restored (so sessions replay exactly)."""

    def __init__(self, seed: Optional[int] = None, state: Optional[list] = None):
        self.r = random.Random(seed)
        self.seed = seed
        if state:
            self.r.setstate((state[0], tuple(state[1]), state[2]))
        self.count = 0

    def d10(self) -> int:
        self.count += 1
        return self.r.randint(1, 10)

    def pick(self, weights: List[int]) -> int:
        """Index chosen with probability weight/total (positive integer weights). One draw from the same stream as the dice."""
        self.count += 1
        n = self.r.randrange(sum(weights))
        for i, w in enumerate(weights):
            if n < w:
                return i
            n -= w
        raise AssertionError("unreachable")

    def state(self) -> list:
        s = self.r.getstate()
        return [s[0], list(s[1]), s[2]]


# ----------------------------------------------------------------------------- core roll
def roll_pool(rng: RNG, pool: int, forced: Optional[List[int]] = None) -> Dict[str, Any]:
    """Roll a pool of d10s. 8+ succeeds; each pair of 10s adds one bonus success.
    Pool <= 0: chance die, succeeds only on a 10 (no bonus). `forced` supplies dice for tests."""
    pool = int(pool)
    if pool <= 0:
        d = forced[0] if forced else rng.d10()
        succ = 1 if d == 10 else 0
        ones = 1 if d == 1 else 0
        return {"pool": pool, "chance_die": True, "dice": [d], "successes": succ, "tens": 1 if d == 10 else 0,
                "bonus": 0, "ones": ones, "snag": ones > succ}
    dice = list(forced) if forced is not None else [rng.d10() for _ in range(pool)]
    base = sum(1 for x in dice if x >= 8)
    tens = sum(1 for x in dice if x == 10)
    bonus = tens // 2
    succ = base + bonus
    ones = sum(1 for x in dice if x == 1)
    return {"pool": pool, "chance_die": False, "dice": dice, "successes": succ, "tens": tens,
            "bonus": bonus, "ones": ones, "snag": ones > succ}


def classify(margin: int, successes: Optional[int] = None) -> str:
    """Outcome by margin. RULING (RUL-27): a roll with 0 successes is a Failure at any difficulty."""
    if successes is not None and successes <= 0:
        return "failure_with_consequence"
    if margin >= 1:
        return "clean_success"
    if margin == 0:
        return "success_with_complication"
    if margin == -1:
        return "near_miss"
    return "failure_with_consequence"


def resolve(rng: RNG, pool: int, difficulty: int, label: str = "", forced: Optional[List[int]] = None) -> Dict[str, Any]:
    """Roll a pool against a difficulty and classify the result by margin."""
    difficulty = max(1, int(difficulty))
    r = roll_pool(rng, pool, forced)
    margin = r["successes"] - difficulty
    outcome = classify(margin, r["successes"])
    r.update({
        "label": label, "difficulty": difficulty,
        "difficulty_name": DIFFICULTY_NAMES.get(difficulty, str(difficulty)),
        "margin": margin, "outcome": outcome,
        "edges": margin if margin >= 1 else 0,
        "succeeded": outcome in ("clean_success", "success_with_complication"),
        "snag_effect": None,
    })
    if r["snag"]:
        r["snag_effect"] = ("Add a complication, even to this success." if margin >= 0
                            else "Make the consequence harsher.")
    return r


def success_distribution(pool: int, max_n: int = 12) -> Dict[int, float]:
    """Exact P(successes = k) for a pool (pool >= 1)."""
    if pool <= 0:
        return {0: 0.9, 1: 0.1}
    dist: Dict[int, float] = {}
    pa, pt, px, p1 = 0.2, 0.1, 0.6, 0.1  # 8-9, 10, 2-7, 1
    for k in range(pool + 1):          # ones
        for a in range(pool - k + 1):  # 8-9
            for t in range(pool - k - a + 1):  # tens
                x = pool - k - a - t
                p = comb(pool, k) * comb(pool - k, a) * comb(pool - k - a, t) * (p1 ** k) * (pa ** a) * (pt ** t) * (px ** x)
                s = a + t + t // 2
                dist[s] = dist.get(s, 0.0) + p
    return dist


def p_snag(pool: int) -> float:
    """Exact chance of a Snag (more 1s than successes). Pool <= 0 is the chance die: a Snag on a 1 (as roll_pool)."""
    pool = int(pool)
    if pool <= 0:
        return 0.1
    snag = 0.0
    pa, pt, px, p1 = 0.2, 0.1, 0.6, 0.1
    for k in range(pool + 1):
        for a in range(pool - k + 1):
            for t in range(pool - k - a + 1):
                x = pool - k - a - t
                p = comb(pool, k) * comb(pool - k, a) * comb(pool - k - a, t) * (p1 ** k) * (pa ** a) * (pt ** t) * (px ** x)
                if k > a + t + t // 2:
                    snag += p
    return snag


def odds(pool: int, difficulty: int) -> Dict[str, Any]:
    """Exact odds for a pool vs a difficulty, including outcome breakdown and Snag chance."""
    dist = success_distribution(pool)
    d = int(difficulty)
    out = {"clean_success": 0.0, "success_with_complication": 0.0, "near_miss": 0.0, "failure_with_consequence": 0.0}
    for s, p in dist.items():
        out[classify(s - d, s)] += p
    return {"pool": pool, "difficulty": d,
            "p_success": round(sum(v for s, v in dist.items() if s >= d and s > 0), 4),
            "outcomes": {k: round(v, 4) for k, v in out.items()},
            "p_snag": round(p_snag(pool), 4)}


def contest_odds(pool_a: int, pool_b: int, defender: str = "b") -> Dict[str, Any]:
    """Exact odds for a contest (RUL-31): side a's chance to win outright, lose outright, or tie (a tie goes to the
    defender), the chance each side prevails, and each side's Snag chance."""
    if defender not in ("a", "b"):
        raise ValueError("defender must be 'a' or 'b'")
    da, db = success_distribution(int(pool_a)), success_distribution(int(pool_b))
    win = lose = tie = 0.0
    for sa, pa in da.items():
        for sb, pb in db.items():
            if sa > sb:
                win += pa * pb
            elif sa < sb:
                lose += pa * pb
            else:
                tie += pa * pb
    a_prevails = win + (tie if defender == "a" else 0.0)
    return {"pool_a": int(pool_a), "pool_b": int(pool_b), "defender": defender,
            "p_win": round(win, 4), "p_lose": round(lose, 4), "p_tie_defender_wins": round(tie, 4),
            "p_a_prevails": round(a_prevails, 4), "p_b_prevails": round(1.0 - a_prevails, 4),
            "p_snag_a": round(p_snag(pool_a), 4), "p_snag_b": round(p_snag(pool_b), 4),
            "note": "p_win/p_lose are side a's outright results; a tie goes to the defender (%s) (RUL-31)." % defender}


# ----------------------------------------------------------------------------- characters and foes
def _attr(c: dict, name: str) -> int:
    return int(c.get("attributes", {}).get(name, 0))


def _abil(c: dict, name: str) -> int:
    return int(c.get("abilities", {}).get(name, 0))


def derive_pc(char: dict) -> dict:
    """Build a runtime combatant from a character JSON (see characters/*.json)."""
    a = char["attributes"]
    ab = char.get("abilities", {})
    best_combat = max(ab.get("Athletics", 0), ab.get("Brawl", 0), ab.get("Melee", 0))
    defense = 1 + best_combat // 2
    health_max = a["Body"] + 5
    willpower = a["Soul"] + ab.get("Resolve", 0)
    ap = 4 + (1 if a["Body"] >= 4 or a["Mind"] >= 4 else 0)
    weapons = [TABLES["weapons"][w] if isinstance(w, str) else w for w in char.get("weapons", ["unarmed"])]
    return {
        "id": char["id"], "name": char["name"], "side": "party", "kind": "pc",
        "kit": char.get("kit", ""), "attributes": dict(a), "abilities": dict(ab),
        "specialty": char.get("specialty"), "pools": {},
        "defense": defense, "health_max": health_max, "track": [""] * health_max,
        "ap_max": ap, "ap_left": ap,
        "reserve": char.get("reserve", 0), "reserve_max": char.get("reserve", 0), "reserve_committed": 0,
        "drawn_points": 0, "capacity": char.get("capacity", 0), "access": char.get("access", 0),
        "draw_attribute": char.get("draw_attribute"),
        "willpower": willpower, "willpower_max": willpower,
        "armor": TABLES["armor"].get(char.get("armor", "none"), 0) if isinstance(char.get("armor", 0), str) else char.get("armor", 0),
        "shield": TABLES["shields"].get(char.get("shield", "none"), 0) if isinstance(char.get("shield", 0), str) else char.get("shield", 0),
        "weapons": weapons, "spells": list(char.get("spells", [])), "beliefs": list(char.get("beliefs", [])),
        "patron": char.get("patron"), "favor": (char.get("patron") or {}).get("favor", 0), "debt": 0,
        "conditions": [], "zone": char.get("zone", "Close"), "bonus_dice": 0, "ignore_wound_penalty": False,
        "attacks_received": 0, "braced": False, "initiative": None, "scars": 0, "boons": 0,
    }


def derive_foe(spec: dict) -> dict:
    """Build a foe from a template spec: {name, template, roles[], type, magical, size, group, overrides{}}."""
    base = dict(TABLES["tier_base"][spec["template"]])
    harm_bonus = 0
    mods = []
    for r in spec.get("roles", []):
        mods.append(TABLES["roles"][r])
    if spec.get("type"):
        mods.append(TABLES["types"][spec["type"]])
    for m in mods:
        for k, v in m.items():
            if k == "harm":
                harm_bonus += v
            else:
                base[k] = base.get(k, 0) + v
    tier_num = int(spec["template"][1])
    reserve = 0
    if "Caster" in spec.get("roles", []) or spec.get("magical"):
        reserve = 3 * tier_num if spec.get("reserve") is None else spec["reserve"]
    if spec.get("magical"):
        base["pool"] += 1
    size = spec.get("size")
    if size == "Large":
        base["health"] += 3; harm_bonus += 1; base["defense"] -= 1
    elif size == "Huge":
        base["health"] += 6; harm_bonus += 2; base["defense"] -= 2
    for k, v in (spec.get("overrides") or {}).items():
        base[k] = v
    health = max(1, base["health"])
    default_weapon = {"name": "attack", "base": base["attack_base"] + harm_bonus, "kind": "Wound",
                      "size": "Standard", "ability": "attack", "range": "Close", "piercing": 0, "tags": []}
    weapons = spec.get("weapons") or [spec.get("weapon") or default_weapon]
    for w in weapons:
        w.setdefault("ability", "attack"); w.setdefault("range", "Close"); w.setdefault("piercing", 0); w.setdefault("tags", [])
    return {
        "id": spec["id"], "name": spec["name"], "side": "foe", "kind": "foe",
        "template": spec["template"], "roles": spec.get("roles", []), "type": spec.get("type"),
        "group": bool(spec.get("group")), "abilities_text": spec.get("abilities", []),
        "attributes": {"Body": max(1, health - 5), "Mind": 2, "Soul": 2}, "abilities": {},
        "pools": {"attack": max(0, base["pool"]), "initiative": max(0, base["pool"]), "default": max(0, base["pool"])},
        "defense": max(1, base["defense"]), "health_max": health, "track": [""] * health,
        "ap_max": max(1, base["ap"]), "ap_left": max(1, base["ap"]),
        "reserve": reserve, "reserve_max": reserve, "reserve_committed": 0, "drawn_points": 0,
        "capacity": 0, "access": 0, "draw_attribute": None,
        "willpower": 0, "willpower_max": 0, "armor": spec.get("armor", 0), "shield": 0,
        "weapons": weapons, "spells": list(spec.get("spells", [])),
        "conditions": [], "zone": spec.get("zone", "Near"), "bonus_dice": 0, "ignore_wound_penalty": False,
        "attacks_received": 0, "braced": False, "initiative": None, "notes": spec.get("notes", ""),
    }


# ----------------------------------------------------------------------------- health and harm
def unmarked(c: dict) -> int:
    return sum(1 for x in c["track"] if x == "")


def is_out(c: dict) -> bool:
    return unmarked(c) == 0


def is_dying(c: dict) -> bool:
    return unmarked(c) == 0 and all(x in ("W", "S") for x in c["track"])


def wound_penalty(c: dict) -> int:
    """Dice penalty from Health: 3 or fewer unmarked boxes -> -1, 2 -> -2, 1 -> -3."""
    u = unmarked(c)
    if u == 0:
        return 3
    if u <= 3:
        return 4 - u
    return 0


def condition_names(c: dict) -> List[str]:
    return [x["name"] if isinstance(x, dict) else x for x in c.get("conditions", [])]


def dice_penalty(c: dict) -> int:
    pen = 0 if c.get("ignore_wound_penalty") else wound_penalty(c)
    names = condition_names(c)
    for n in TABLES["condition_die_penalty"]:
        if n in names:
            pen += 1
    return pen


def downgrade(code: str) -> str:
    return {"S": "W", "W": "B", "B": ""}[code]


def mark_box(c: dict, code: str) -> str:
    """Mark one box of harm. If the track is full, upgrade the lowest existing mark."""
    if code == "":
        return "none"
    for i, x in enumerate(c["track"]):
        if x == "":
            c["track"][i] = code
            return "marked"
    for i, x in enumerate(c["track"]):
        if x == "B":
            c["track"][i] = "W"
            return "overflow Bruise->Wound"
    for i, x in enumerate(c["track"]):
        if x == "W":
            c["track"][i] = "S"
            return "overflow Wound->Severe"
    return "no effect (track is all Severe)"


def apply_harm(c: dict, kind: str, boxes: int, armor: int = 0, piercing: int = 0, ignore_armor: int = 0) -> Dict[str, Any]:
    """Apply `boxes` of harm of `kind` ('Bruise'/'Wound'/'Severe'). Armor reduces that many boxes by one kind."""
    code = KIND_CODE[kind] if kind in KIND_CODE else kind
    eff_armor = max(0, armor - piercing - ignore_armor)
    log = []
    marked = {"B": 0, "W": 0, "S": 0}
    for i in range(int(boxes)):
        k = downgrade(code) if i < eff_armor else code
        if k == "":
            log.append("absorbed")
            continue
        log.append(mark_box(c, k))
        marked[k] += 1
    return {"target": c["name"], "kind": kind, "boxes": boxes, "armor_applied": eff_armor, "marked": marked,
            "notes": log, "track": "".join(x or "-" for x in c["track"]), "unmarked": unmarked(c),
            "penalty": wound_penalty(c) if unmarked(c) else None, "out": is_out(c), "dying": is_dying(c)}


def heal(c: dict, boxes: int, allow_severe: bool = False) -> Dict[str, Any]:
    healed = 0
    for code in (["W", "B"] + (["S"] if allow_severe else [])):
        for i in range(len(c["track"])):
            if healed >= boxes:
                break
            if c["track"][i] == code:
                c["track"][i] = ""
                healed += 1
    return {"target": c["name"], "healed": healed, "track": "".join(x or "-" for x in c["track"]),
            "out": is_out(c), "dying": is_dying(c)}


# ----------------------------------------------------------------------------- pools and difficulty
def pc_pool(c: dict, attribute: str, ability: str, specialty_applies: bool = False) -> int:
    n = _attr(c, attribute) + _abil(c, ability)
    if specialty_applies and c.get("specialty"):
        n += 1
    return n


def effective_pool(c: dict, base_pool: int, extra_dice: int = 0, consume_bonus: bool = True) -> Dict[str, int]:
    bonus = c.get("bonus_dice", 0)
    pen = dice_penalty(c)
    total = base_pool + extra_dice + bonus - pen
    drops = list(c.get("cap_dropped") or [])
    if consume_bonus:
        c["bonus_dice"] = 0
        c["aid_bank"] = []      # banked Aid is part of bonus_dice and is used up with it
        c["belief_bank"] = 0    # banked Belief dice too (engine 0.28)
        c["cap_dropped"] = []
    out = {"base": base_pool, "extra": extra_dice, "bonus_dice": bonus, "penalty": pen, "total": total}
    if drops:   # engine 0.28: the +3 bonus cap (R-ROLL-7) dropped dice before this roll; say how many and from where
        out["cap_dropped"] = {"dice": sum(d.get("dice", 0) for d in drops), "from": drops,
                              "note": "The +3 bonus cap (R-ROLL-7) dropped these dice before this roll; they are not in the pool."}
    return out


def target_difficulty(target: dict, attacker_position: int = 0, ranged: bool = False, area: bool = False) -> Dict[str, Any]:
    """Difficulty to hit `target`: Defense, shield, brace, conditions, Position, extra attackers."""
    d = target["defense"]
    parts = {"defense": d}
    names = condition_names(target)
    if "Off-balance" in names:
        d = max(1, d - 1); parts["off_balance"] = -1
    if "Surprised" in names:
        d = max(1, d - 1); parts["surprised"] = -1
    shield = target.get("shield", 0)
    if shield:
        d += shield; parts["shield"] = shield   # RULING: a buckler is treated like a shield; the buckler melee-only limit is not modeled
    if target.get("braced"):
        d += 1; parts["braced"] = 1
    if target.get("attacks_received", 0) > 0:
        d += target["attacks_received"]; parts["multiple_attacks"] = target["attacks_received"]
    if "Exposed" in names:
        d -= 1; parts["exposed"] = -1
    if attacker_position:
        d += -1 if attacker_position > 0 else 1; parts["position"] = -1 if attacker_position > 0 else 1
    return {"difficulty": max(1, d), "parts": parts}


def spell_difficulty(level: int, kind: str = "spell") -> int:
    """Working difficulty: levels 1-2 -> 1, 3-4 -> 2, 5-6 -> 3. A spell is one lower, minimum 1."""
    w = 1 if level <= 2 else 2 if level <= 4 else 3 if level <= 6 else 4
    return max(1, w - 1) if kind == "spell" else w


def ap_for_level(level: int) -> int:
    return 2 if level <= 2 else 3


# ----------------------------------------------------------------------------- scorpion die
def scorpion_check(rng: RNG, circle: int, place: str, main_failed: bool = False, pushed: bool = False,
                   willpower_spent: int = 0, working_rating: int = 0, forced_roll: Optional[int] = None) -> Dict[str, Any]:
    """GM-only hidden roll for a risky draw. Triggers on 1 (Circle 1), 1-2 (Circle 2), 1-3 (Circle 3); Circle 4 always."""
    circle = int(circle)
    thr = TABLES["scorpion"]["threshold"].get(str(circle), 10)
    roll = forced_roll if forced_roll is not None else rng.d10()
    triggered = roll <= thr
    out = {"gm_only": True, "circle": circle, "place": place, "roll": roll, "threshold": thr, "triggered": triggered}
    if not triggered:
        out["tier"] = None
        out["effect"] = None
        out["narration_hint"] = "No scorpion. Say nothing: the absence of trouble should look ordinary."
        return out
    tier = circle + (1 if main_failed else 0) + (1 if pushed else 0) - int(willpower_spent) - (1 if working_rating >= 3 else 0)
    tier = max(1, min(5, tier))
    table = TABLES["scorpion"]["tables"][place]
    out.update({"tier": tier, "effect": table[str(tier)], "table": place,
                "tells": TABLES["scorpion"]["tells"],
                "narration_hint": "Deliver through the fiction and the tells. Entity results may be a delayed fuse."})
    return out


# ----------------------------------------------------------------------------- initiative, rounds, clocks
def roll_initiative(rng: RNG, combatants: Dict[str, dict], round_no: int = 1) -> Dict[str, Any]:
    rows = []
    for cid, c in combatants.items():
        if is_out(c):
            continue
        if c["kind"] == "pc":
            pool = _attr(c, "Mind") + _abil(c, "Awareness")
        else:
            pool = c["pools"]["initiative"]
        r = roll_pool(rng, pool)
        surprised = "Surprised" in condition_names(c)
        c["initiative"] = {"successes": r["successes"], "pool": pool, "dice": r["dice"]}
        rows.append((surprised, -r["successes"], -_attr(c, "Body"), 0 if c["side"] == "party" else 1, cid))
    rows.sort()
    order = [r[-1] for r in rows]
    return {"order": order, "details": {cid: combatants[cid]["initiative"] for cid in order}}


def momentum(order: List[str], cid: str, direction: str) -> List[str]:
    i = order.index(cid)
    j = i - 1 if direction == "up" else i + 1
    if 0 <= j < len(order):
        order[i], order[j] = order[j], order[i]
    return order


def next_round(state: dict) -> Dict[str, Any]:
    state["round"] = state.get("round", 0) + 1
    rn = state["round"]
    for c in state["combatants"].values():
        names = condition_names(c)
        c["ap_left"] = 0 if ("Surprised" in names and rn == 1) else c["ap_max"]
        c["attacks_received"] = 0
        c["braced"] = False
        c["ignore_wound_penalty"] = False
        keep = []
        for cond in c["conditions"]:
            if isinstance(cond, dict) and cond["name"] in ("Off-balance", "Exposed") and rn > cond.get("round", 0) + 1:
                continue
            if isinstance(cond, dict) and cond["name"] == "Surprised" and rn > 1:
                continue
            keep.append(cond)
        c["conditions"] = keep
    msg = None
    if rn >= 3:
        msg = ("Round %d. Exchanges should last three rounds or fewer. Ask whether the scene still serves its purpose. "
               "At round 3, wrap up with diceless actions or one high-risk roll." % rn)
    return {"round": rn, "reminder": msg, "ap": {cid: c["ap_left"] for cid, c in state["combatants"].items()}}


def clock_advance(clock: dict, outcome: str, edges: int = 0) -> Dict[str, Any]:
    fill = {"clean_success": 1 + edges, "success_with_complication": 1, "near_miss": 1, "failure_with_consequence": 0}[outcome]
    clock["filled"] = min(clock["size"], clock["filled"] + fill)
    return {"id": clock["id"], "filled": clock["filled"], "size": clock["size"], "full": clock["filled"] >= clock["size"],
            "added": fill,
            "side_effect": {"success_with_complication": "add a complication", "near_miss": "at a cost",
                            "failure_with_consequence": "a consequence"}.get(outcome)}
