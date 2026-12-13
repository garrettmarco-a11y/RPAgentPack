"""Stateful session tools for Wyrd Star agents.

A session is a JSON file holding the party, foes, initiative order, clocks, RNG state, and a log.
Every tool takes the session state and keyword args, mutates the state, and returns a result dict.
Results containing `"gm_only": true` must never be shown to player agents.
"""
from __future__ import annotations

import json
import os
import shutil
from typing import Any, Dict, List, Optional

from . import engine as E
from . import ledger as L

ENGINE_VERSION = "0.28-playtest"
ADVANCEMENT_FILE = "character_advancement.json"   # campaign carry-over, next to the state file (not archived by session_new)

PACK_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CHAR_DIR = os.path.join(PACK_ROOT, "characters")


def find_project_root(start: str = PACK_ROOT) -> Optional[str]:
    """The roleplay project root is the nearest parent that contains ACTIVE_CAMPAIGN.md (or CORE_RULES.md)."""
    d = os.path.abspath(start)
    for _ in range(6):
        if os.path.exists(os.path.join(d, "ACTIVE_CAMPAIGN.md")) or os.path.exists(os.path.join(d, "CORE_RULES.md")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return None


PROJECT_ROOT = find_project_root()
# Mechanical state lives in the project's memory/mechanical_state/ when the ruleset is installed in a project;
# otherwise next to the ruleset. WYRDSTAR_STATE overrides both.
if os.environ.get("WYRDSTAR_STATE"):
    DEFAULT_STATE = os.environ["WYRDSTAR_STATE"]
elif PROJECT_ROOT:
    DEFAULT_STATE = os.path.join(PROJECT_ROOT, "memory", "mechanical_state", "session.json")
else:
    DEFAULT_STATE = os.path.join(PACK_ROOT, "state", "session.json")


class ToolError(Exception):
    pass


# ----------------------------------------------------------------------------- persistence
def load_state(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_state(state: dict, path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, ensure_ascii=False)


def _rng(state: dict) -> E.RNG:
    return E.RNG(seed=state.get("seed"), state=state.get("rng_state"))


def _store_rng(state: dict, rng: E.RNG) -> None:
    state["rng_state"] = rng.state()
    state["rolls"] = state.get("rolls", 0) + 0  # counter is advanced per tool call below


def _get(state: dict, name: str) -> dict:
    """Find a combatant by id or by case-insensitive name."""
    cs = state["combatants"]
    if name in cs:
        return cs[name]
    low = name.lower()
    for c in cs.values():
        if c["name"].lower() == low or c["id"].lower() == low:
            return c
    for c in cs.values():
        if low in c["name"].lower():
            return c
    raise ToolError("No combatant matches '%s'. Known: %s" % (name, ", ".join(cs)))


def load_character(char_id: str) -> dict:
    path = os.path.join(CHAR_DIR, char_id + ".json")
    if not os.path.exists(path):
        raise ToolError("Unknown character id '%s'. Available: %s" % (
            char_id, ", ".join(sorted(f[:-5] for f in os.listdir(CHAR_DIR) if f.endswith(".json")))))
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _public(c: dict) -> dict:
    """A compact status line for a combatant."""
    return {"id": c["id"], "name": c["name"], "side": c["side"], "zone": c["zone"],
            "track": "".join(x or "-" for x in c["track"]), "unmarked": E.unmarked(c),
            "wound_penalty": E.wound_penalty(c) if E.unmarked(c) else None,
            "out": E.is_out(c), "dying": E.is_dying(c),
            "defense": c["defense"], "ap": "%d/%d" % (c["ap_left"], c["ap_max"]),
            "reserve": "%d/%d (committed %d)" % (c["reserve"], c["reserve_max"], c["reserve_committed"]) if c["reserve_max"] else "0",
            "willpower": "%d/%d" % (c["willpower"], c["willpower_max"]) if c["willpower_max"] else "-",
            "conditions": E.condition_names(c), "bonus_dice": c["bonus_dice"]}


def in_exchange(state: dict) -> bool:
    """An exchange is running while an initiative order is active (set by initiative, cleared by end_exchange/scene_set)."""
    return bool(state.get("order"))


def _spend_ap(c: dict, cost: int, state: dict) -> int:
    """Spend AP and return the amount actually spent. RULING (RUL-28): no AP is spent outside an exchange."""
    if not in_exchange(state):
        return 0
    if not state.get("enforce_ap", True):
        spent = min(cost, c["ap_left"])
        c["ap_left"] = max(0, c["ap_left"] - cost)
        return spent
    if c["ap_left"] < cost:
        raise ToolError("%s has %d AP left and this action costs %d." % (c["name"], c["ap_left"], cost))
    c["ap_left"] -= cost
    return cost


def _expire_aid(c: dict, scopes: tuple) -> int:
    """Remove banked Aid dice whose scope has ended (RUL-32). Returns how many lapsed."""
    bank = c.get("aid_bank") or []
    if c.get("cap_dropped"):   # engine 0.28: a dropped Aid die's report lapses with the Aid it would have been
        c["cap_dropped"] = [d for d in c["cap_dropped"] if d.get("scope") not in scopes]
    lapsed = sum(1 for s in bank if s in scopes)
    if lapsed:
        c["aid_bank"] = [s for s in bank if s not in scopes]
        c["bonus_dice"] = max(0, c.get("bonus_dice", 0) - lapsed)
    return lapsed


def _reset_exchange(state: dict, aid_scopes: tuple) -> Dict[str, int]:
    state["round"] = 0
    state["order"] = []
    lapsed = {}
    for c in state["combatants"].values():
        c["ap_left"] = c["ap_max"]
        c["attacks_received"] = 0
        c["braced"] = False
        n = _expire_aid(c, aid_scopes)
        if n:
            lapsed[c["id"]] = n
    return lapsed


# ----------------------------------------------------------------------------- tools: session
def advancement_path(state_path: str) -> str:
    return os.path.join(L.paths(state_path)["dir"], ADVANCEMENT_FILE)


def load_advancement(state_path: str) -> dict:
    """The carry-over file, keyed by campaign so one campaign's advancement never reaches another's fresh pregens:
    {"campaigns": {campaign: {"characters": {id: {"abilities": {name: rating}, "access": n, "spells_added": [name]}}}},
    "history": [...]}. access and spells_added are optional (CHG-049)."""
    p = advancement_path(state_path) if state_path else ""
    if not p or not os.path.exists(p):
        return {"campaigns": {}, "history": []}
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise ToolError("The advancement file %s cannot be read (%s). Fix it or move it aside; nothing was changed." % (p, e))
    if not isinstance(data, dict) or "characters" in data:
        raise ToolError("The advancement file %s has untagged entries. Put them under campaigns.<campaign id>; nothing was changed." % p)
    data.setdefault("campaigns", {})
    data.setdefault("history", [])
    return data


def session_new(state: Optional[dict], name: str = "session", seed: Optional[int] = None, party: Optional[List[str]] = None,
                foes: Optional[List[dict]] = None, enforce_ap: bool = True, carry_over: bool = True, campaign: str = "",
                party_from_sealed_choice: str = "", _state_path: str = "", **_) -> dict:
    party_source = None
    if party_from_sealed_choice:               # GM ONLY: the party is the result of a sealed_choice in the current session
        if party:
            raise ToolError("Give party or party_from_sealed_choice, not both. Nothing was changed.")
        party, party_source = _party_from_sealed(party_from_sealed_choice, _state_path)
    seed_source = "given"
    if seed is None:
        seed = int.from_bytes(os.urandom(4), "big") & 0x7FFFFFFF   # an unseeded session draws its seed from the OS
        seed_source = "os_random"
    adv = load_advancement(_state_path) if (carry_over and campaign and _state_path) else {"campaigns": {}}
    chars = (adv["campaigns"].get(campaign) or {}).get("characters") or {}
    applied: Dict[str, Dict[str, Any]] = {}
    st = {"name": name, "seed": seed, "rng_state": None, "round": 0, "scene": {"goal": None, "name": None},
          "combatants": {}, "order": [], "clocks": {}, "attention": 0, "log": [], "notes": [], "rolls": 0,
          "enforce_ap": enforce_ap, "calls": 0}
    if campaign:
        st["campaign"] = campaign
    for cid in party or []:
        char = load_character(cid)
        entry = chars.get(cid) or {}
        over = entry.get("abilities") or {}
        done: Dict[str, Any] = {}
        if over:
            char = dict(char, abilities=dict(char.get("abilities", {}), **{k: int(v) for k, v in over.items()}))
            done.update(over)
        if "access" in entry:              # carried Access (RUL-38), bought between sessions
            acc = entry["access"]
            if isinstance(acc, bool) or not isinstance(acc, int) or not 0 <= acc <= 5:
                raise ToolError("Carry-over for %s: access must be a whole number 0-5 (got %r). Nothing was changed." % (cid, acc))
            char = dict(char, access=acc)
            done["access"] = acc
        added = entry.get("spells_added") or []
        if added:                          # carried spells (R-REW-2), appended to the sheet's spells
            if not isinstance(added, list) or not all(isinstance(s, str) for s in added):
                raise ToolError("Carry-over for %s: spells_added must be a list of spell names. Nothing was changed." % cid)
            unknown = [s for s in added if s not in E.TABLES["spells"]]
            if unknown:
                raise ToolError("Carry-over for %s names unknown spells %s. Known spells: %s. Nothing was changed." % (
                    cid, unknown, ", ".join(E.TABLES["spells"])))
            spells = list(char.get("spells", []))
            new = [s for s in added if s not in spells]
            char = dict(char, spells=spells + new)
            done["spells_added"] = new
        if done:
            applied[cid] = done
        c = E.derive_pc(char)
        st["combatants"][c["id"]] = c
    for spec in foes or []:
        c = E.derive_foe(spec)
        st["combatants"][c["id"]] = c
    out = {"_new_state": st, "created": name, "seed": seed, "seed_source": seed_source, "party": party or [],
           "foes": [f["id"] for f in foes or []], "campaign": campaign or None, "advancements_applied": applied}
    if party_source:
        out["party_source"] = party_source
    if seed_source == "os_random":
        out["seed_note"] = "No seed was given, so a random seed was drawn from the OS. Record it: the same seed and calls replay the same dice."
    return out


def _resolve_pregen(token: str, ids: List[str]) -> Optional[str]:
    """A party label part is a pregen id ('wren_tallow') or one unique part of one ('wren', 'halloran')."""
    t = token.strip().lower()
    if t in ids:
        return t
    hits = [i for i in ids if t and t in i.split("_")]
    return hits[0] if len(hits) == 1 else None


def _party_from_sealed(roll_id: str, state_path: str):
    """Read the party from a sealed_choice in the CURRENT session's sealed ledger (before session_new archives it).
    The chosen label is pregen ids or unique name parts joined by '+'. Errors never echo the chosen label, so a
    roll_id for some other sealed choice cannot be probed through this parameter."""
    rid = (roll_id or "").strip()
    nothing = " Nothing was changed."
    if not state_path:
        raise ToolError("party_from_sealed_choice needs a session file with a sealed ledger." + nothing)
    P = L.paths(state_path)
    if not os.path.exists(P["sealed"]):
        raise ToolError("party_from_sealed_choice: the current session has no sealed ledger. Make the choice with "
                        "sealed_choice in this session first." + nothing)
    v = L.verify_chain(P["sealed"])
    if not v["ok"]:
        raise ToolError("SEALED LEDGER FAILED VERIFICATION (%s), so the party choice cannot be trusted. Run verify_state."
                        % "; ".join(v["errors"]) + nothing)
    found = [e for e in L.read_jsonl(P["sealed"]) if e.get("kind") == "sealed_roll" and e.get("roll_id") == rid]
    if not found:
        raise ToolError("party_from_sealed_choice: no sealed roll '%s' in the current session's sealed ledger. Make it with "
                        "sealed_choice in this session, before this session_new archives the ledger." % rid + nothing)
    e = found[0]
    if e.get("tool") != "sealed_choice":
        raise ToolError("party_from_sealed_choice: '%s' is not a sealed_choice." % rid + nothing)
    ids = sorted(f[:-5] for f in os.listdir(CHAR_DIR) if f.endswith(".json"))
    parts = str(e.get("chosen", "")).split("+")
    party = [_resolve_pregen(t, ids) for t in parts]
    if None in party or len(set(party)) != len(party):
        raise ToolError("party_from_sealed_choice: the chosen option of '%s' is not a party label (pregen ids, or unique "
                        "parts of them such as 'wren', joined by '+', with no repeats). The label is not shown here."
                        % rid + nothing)
    return party, {"roll_id": rid, "sealed_ref": e["seq"], "entry_hash": e["hash"]}


GM_ONLY_ARGS = {"session_new": ("party_from_sealed_choice",)}


def gm_only_arg_refusal(tool: str, args: Optional[dict]) -> Optional[dict]:
    """For a player-role server: refuse a call that uses a GM-only parameter. None if the call is allowed."""
    used = [a for a in GM_ONLY_ARGS.get(tool, ()) if (args or {}).get(a)]
    if used:
        return {"ok": False, "error": "GM-only parameter: %s. Nothing was changed." % ", ".join(used)}
    return None


def session_state(state: dict, who: Optional[str] = None, **_) -> dict:
    cs = [state["combatants"][who]] if who and who in state["combatants"] else list(state["combatants"].values())
    out = {"name": state["name"], "round": state["round"], "scene": state["scene"], "order": state["order"],
           "combatants": [_public(c) for c in cs],
           "clocks": {k: "%d/%d" % (v["filled"], v["size"]) for k, v in state["clocks"].items()},
           "attention": state["attention"], "rolls_made": state.get("rolls", 0)}
    return out


def scene_set(state: dict, name: Optional[str] = None, goal: Optional[str] = None, **_) -> dict:
    if name is not None:
        state["scene"]["name"] = name
    if goal is not None:
        state["scene"]["goal"] = goal
    lapsed = _reset_exchange(state, ("exchange", "scene"))
    out = {"scene": state["scene"], "note": "Players set the scene goal. The GM has the final say on changing or ending the scene."}
    if lapsed:
        out["aid_lapsed"] = lapsed
    return out


def end_exchange(state: dict, **_) -> dict:
    """End the current exchange: clear the initiative order, reset the round, restore AP, and lapse Aid banked during
    the exchange (RUL-32). Outside an exchange no AP is spent (RUL-28)."""
    was = in_exchange(state)
    lapsed = _reset_exchange(state, ("exchange",))
    return {"ended": was, "round": 0, "aid_lapsed": lapsed,
            "note": "Out of the exchange: actions cost no AP. Aid banked from now lapses at the end of the scene."}


def place(state: dict, who: str, zone: str, **_) -> dict:
    c = _get(state, who)
    c["zone"] = zone
    return {"name": c["name"], "zone": zone}


# ----------------------------------------------------------------------------- tools: dice
def roll(state: Optional[dict], pool: int, difficulty: int, label: str = "", rng: Optional[E.RNG] = None, **_) -> dict:
    return E.resolve(rng, pool, difficulty, label)


ATTRIBUTES = ("Body", "Mind", "Soul")   # R-CHAR-1
ABILITIES = ("Athletics", "Brawl", "Melee", "Ranged", "Stealth", "Survival", "Pilot", "Larceny",          # R-CHAR-2
             "Craft", "Investigation", "Lore", "Medicine", "Technology", "Awareness", "Languages", "Society",
             "Command", "Deceit", "Empathy", "Persuasion", "Resolve", "Intuition", "Performance",
             "Working", "Spellcraft", "Rites", "Sensing", "Transmutation")


def _check_names(c: dict, attribute: str, ability: str) -> None:
    """A party character's roll must name a real Attribute and Ability; an unknown name would silently count as 0."""
    if c["kind"] != "pc":
        return
    if attribute not in ATTRIBUTES:
        raise ToolError("Unknown attribute %r. Use one of %s (R-CHAR-1). Nothing was changed." % (attribute, ", ".join(ATTRIBUTES)))
    if ability not in ABILITIES:
        raise ToolError("Unknown ability %r. Use an Ability from R-CHAR-2 (for example Awareness, Athletics, Lore). "
                        "Nothing was changed." % (ability,))


def check(state: dict, who: str, attribute: str, ability: str, difficulty: int, specialty: bool = False,
          extra_dice: int = 0, label: str = "", rng: Optional[E.RNG] = None, **_) -> dict:
    """An ordinary skill check for a combatant: Attribute + Ability vs a difficulty."""
    c = _get(state, who)
    _check_names(c, attribute, ability)
    base = E.pc_pool(c, attribute, ability, specialty) if c["kind"] == "pc" else c["pools"]["default"]
    ep = E.effective_pool(c, base, extra_dice)
    r = E.resolve(rng, ep["total"], difficulty, label or "%s %s+%s" % (c["name"], attribute, ability))
    r["who"] = c["name"]
    r["who_id"] = c["id"]
    r["attribute"], r["ability"] = attribute, ability
    r["ability_rating"] = int(c["abilities"].get(ability, 0)) if c["kind"] == "pc" else None
    r["pool_breakdown"] = ep
    return r


def initiative(state: dict, rng: Optional[E.RNG] = None, **_) -> dict:
    starting = not state.get("round")
    res = E.roll_initiative(rng, state["combatants"], state.get("round", 0) or 1)
    state["order"] = res["order"]
    if starting:                       # the exchange starts at round 1 (next_round then moves to round 2)
        state["round"] = 1
        for c in state["combatants"].values():
            if "Surprised" in E.condition_names(c):
                c["ap_left"] = 0
    res["round"] = state["round"]
    res["order_names"] = [state["combatants"][i]["name"] for i in res["order"]]
    return res


def momentum(state: dict, who: str, direction: str, **_) -> dict:
    c = _get(state, who)
    state["order"] = E.momentum(state["order"], c["id"], direction)
    return {"order": [state["combatants"][i]["name"] for i in state["order"]]}


def next_round(state: dict, **_) -> dict:
    return E.next_round(state)


# ----------------------------------------------------------------------------- tools: combat
def attack(state: dict, attacker: str, target: str, weapon: str = "", position: int = 0, extra_dice: int = 0,
           specialty: bool = False, edges_spent: Optional[Dict[str, int]] = None, free: bool = False, rng: Optional[E.RNG] = None, **_) -> dict:
    """A weapon attack. Costs AP by weapon size (free=True for abilities that grant a free attack). Rolls vs the target's Defense and applies harm automatically.
    position: +1 attacker has Position, -1 target has Position. edges_spent: {"harm":n,"ignore_armor":n} from clean-success extras."""
    a, t = _get(state, attacker), _get(state, target)
    if E.is_out(a):
        raise ToolError("%s is out of the fight." % a["name"])
    w = None
    for cand in a["weapons"]:
        if not weapon or cand["name"].replace(" ", "_") == weapon.replace(" ", "_") or cand["name"] == weapon:
            w = cand
            break
    if w is None:
        raise ToolError("%s has no weapon '%s'. Has: %s" % (a["name"], weapon, [x["name"] for x in a["weapons"]]))
    names = E.condition_names(a)
    if "Blinded" in names and w.get("ability") == "Ranged":
        raise ToolError("%s is Blinded and cannot make ranged attacks." % a["name"])
    cost = E.TABLES["weapon_ap"][w["size"]]
    if free:
        cost = 0   # an ability that grants a free attack (for example Sentinel)
    else:
        cost = _spend_ap(a, cost, state)
    if a["kind"] == "pc":
        base = E.pc_pool(a, "Body", w["ability"], specialty)
    else:
        base = a["pools"]["attack"]
    ep = E.effective_pool(a, base, extra_dice)
    diff = E.target_difficulty(t, position, ranged=w.get("ability") == "Ranged")
    r = E.resolve(rng, ep["total"], diff["difficulty"], "%s attacks %s with %s" % (a["name"], t["name"], w["name"]))
    t["attacks_received"] = t.get("attacks_received", 0) + 1
    pc = a["kind"] == "pc"
    res = {"attacker": a["name"], "target": t["name"], "weapon": w["name"], "ap_spent": cost,
           "pool_breakdown": ep, "difficulty_breakdown": diff, "roll": r,
           "attacker_id": a["id"], "attribute": "Body" if pc else "", "ability": w.get("ability", "") if pc else "",
           "ability_rating": int(a["abilities"].get(w.get("ability", ""), 0)) if pc else None}
    if r["outcome"] in ("clean_success", "success_with_complication"):
        edges = edges_spent or {}
        harm_extra = r["edges"] if r["outcome"] == "clean_success" else 0
        harm_extra_to_harm = min(harm_extra, harm_extra if not edges else int(edges.get("harm", harm_extra)))
        boxes = w["base"] + harm_extra_to_harm
        res["harm"] = E.apply_harm(t, w["kind"], boxes, armor=t.get("armor", 0), piercing=w.get("piercing", 0),
                                   ignore_armor=int(edges.get("ignore_armor", 0)))
        res["edges_available"] = r["edges"]
    elif r["outcome"] == "near_miss":
        res["near_miss"] = ("Choose: miss, or hit at a cost (mark a Bruise or Wound on the attacker, spend reserve, take a complication, "
                            "or strain a Belief or Relationship). If the GM allows the hit, call apply_harm for the base harm: %d %s." % (w["base"], w["kind"]))
    else:
        res["consequence"] = "Miss. The opponent gains Position, an opening, or a hit on the attacker."
    res["target_status"] = _public(t)
    return res


def maneuver(state: dict, actor: str, target: str, attribute: str = "Body", ability: str = "Brawl", size: str = "minor",
             condition: str = "", position: int = 0, extra_dice: int = 0, rng: Optional[E.RNG] = None, **_) -> dict:
    """A maneuver (Minor 2 AP or Major 3 AP). Rolls vs the target's Defense. On clean success or success with a
    complication the named condition is applied (or the actor gains Position, which the GM tracks)."""
    a, t = _get(state, actor), _get(state, target)
    _check_names(a, attribute, ability)
    cost = 2 if size == "minor" else 3
    cost = _spend_ap(a, cost, state)
    base = E.pc_pool(a, attribute, ability) if a["kind"] == "pc" else a["pools"]["default"]
    ep = E.effective_pool(a, base, extra_dice)
    diff = E.target_difficulty(t, position)
    r = E.resolve(rng, ep["total"], diff["difficulty"], "%s maneuvers against %s" % (a["name"], t["name"]))
    t["attacks_received"] = t.get("attacks_received", 0) + 1
    pc = a["kind"] == "pc"
    res = {"actor": a["name"], "target": t["name"], "ap_spent": cost, "pool_breakdown": ep,
           "difficulty_breakdown": diff, "roll": r, "actor_id": a["id"], "attribute": attribute if pc else "",
           "ability": ability if pc else "", "ability_rating": int(a["abilities"].get(ability, 0)) if pc else None}
    if r["succeeded"]:
        if condition:
            _add_condition(state, t, condition)
            res["applied_condition"] = condition
        else:
            res["effect"] = "The actor gains Position (the GM tracks it; pass position=1 to later attacks)."
    return res


def _add_condition(state: dict, c: dict, name: str) -> None:
    if name not in E.TABLES["conditions"]:
        raise ToolError("Unknown condition '%s'. Known: %s" % (name, ", ".join(E.TABLES["conditions"])))
    if name in E.condition_names(c):
        return
    c["conditions"].append({"name": name, "round": state.get("round", 0)})


def condition(state: dict, who: str, name: str, op: str = "add", **_) -> dict:
    c = _get(state, who)
    if op == "add":
        _add_condition(state, c, name)
    else:
        c["conditions"] = [x for x in c["conditions"] if (x["name"] if isinstance(x, dict) else x) != name]
    return {"name": c["name"], "conditions": E.condition_names(c), "meaning": E.TABLES["conditions"].get(name)}


def brace(state: dict, who: str, **_) -> dict:
    c = _get(state, who)
    _spend_ap(c, 1, state)
    c["braced"] = True
    return {"name": c["name"], "braced": True, "note": "+1 difficulty to hit until the start of their next turn."}


def aid(state: dict, helper: str, ally: str, **_) -> dict:
    """Aid costs a Minor action (2 AP, only during an exchange) and gives the ally +1 die on their next roll, up to +3.
    RULING (RUL-32): Aid banked during an exchange lapses at its end; Aid banked outside one lapses at the end of the scene."""
    h, a = _get(state, helper), _get(state, ally)
    spent = _spend_ap(h, 2, state)
    scope = "exchange" if in_exchange(state) else "scene"
    before = a.get("bonus_dice", 0)
    a["bonus_dice"] = min(3, before + 1)
    out = {"helper": h["name"], "ally": a["name"], "ally_bonus_dice": a["bonus_dice"], "ap_spent": spent,
           "lapses_at": "end of the exchange" if scope == "exchange" else "end of the scene"}
    if a["bonus_dice"] > before:
        a.setdefault("aid_bank", []).append(scope)
    else:   # engine 0.28: the cap is no longer silent; the drop is reported here and on the ally's next roll
        drop = {"source": "Aid from %s" % h["name"], "dice": 1, "scope": scope}
        a.setdefault("cap_dropped", []).append(drop)
        out["cap_dropped"] = {"dice": 1, "from": [drop],
                              "note": "%s already has +%d banked: the +3 bonus cap (R-ROLL-7) drops this Aid die." % (a["name"], before)}
    return out


def clear_bonus(state: dict, who: str, reason: str = "", **_) -> dict:
    """GM correction: clear every banked bonus die (Aid and Willpower) on a combatant. Logged with the reason."""
    c = _get(state, who)
    if not reason.strip():
        raise ToolError("clear_bonus needs a reason (it is a GM correction and is logged).")
    had = c.get("bonus_dice", 0)
    c["bonus_dice"] = 0
    c["aid_bank"] = []
    c["belief_bank"] = 0
    c["cap_dropped"] = []
    return {"name": c["name"], "cleared": had, "bonus_dice": 0, "reason": reason}


def apply_harm(state: dict, target: str, kind: str, boxes: int, armor: Optional[int] = None, piercing: int = 0, **_) -> dict:
    t = _get(state, target)
    return E.apply_harm(t, kind, boxes, armor=t.get("armor", 0) if armor is None else armor, piercing=piercing)


def heal(state: dict, target: str, boxes: int, allow_severe: bool = False, **_) -> dict:
    return E.heal(_get(state, target), boxes, allow_severe)


# ----------------------------------------------------------------------------- tools: aether
def cast(state: dict, caster: str, spell: str = "", target: str = "", level: int = 0, kind: str = "spell",
         harm_kind: str = "", harm_boxes: int = 0, extra_dice: int = 0, specialty: bool = False,
         difficulty: Optional[int] = None, rng: Optional[E.RNG] = None, **_) -> dict:
    """Cast a known spell, or an improvised working (kind='working', with level and optional harm_kind).
    Costs reserve (spell = level, working = level+1) and AP (levels 1-2 Minor, 3+ Major).
    RULING: attack spells roll against the target's Defense; other effects roll against the spell difficulty.
    Engine 0.28: a working may take `difficulty` (default: the level's working difficulty). It is used for the roll
    and recorded, so marks_report sees it. It does not apply to an attack working rolled against a target's Defense."""
    if difficulty is not None:
        if kind != "working":
            raise ToolError("difficulty applies only to kind='working'; a spell's difficulty comes from its level. Nothing was changed.")
        if not 1 <= int(difficulty) <= 5:
            raise ToolError("difficulty must be 1-5. Nothing was changed.")
        if harm_kind and target:
            raise ToolError("An attack working against a target rolls against its Defense; don't give a difficulty. Nothing was changed.")
        difficulty = int(difficulty)
    c = _get(state, caster)
    meta = None
    if kind == "spell":
        if spell not in E.TABLES["spells"]:
            raise ToolError("Unknown spell '%s'. Known spells: %s" % (spell, ", ".join(E.TABLES["spells"])))
        if spell not in c.get("spells", []) and c["kind"] == "pc":
            raise ToolError("%s does not know %s. Knows: %s" % (c["name"], spell, c.get("spells", [])))
        meta = E.TABLES["spells"][spell]
        level = meta["level"]
    elif level <= 0:
        raise ToolError("A working needs a level (1-6).")
    cost = level if kind == "spell" else level + 1
    pay_from_draw = min(c.get("drawn_points", 0), cost)
    pay_from_reserve = cost - pay_from_draw
    available = c["reserve"] - c["reserve_committed"]
    if pay_from_reserve > available:
        raise ToolError("%s needs %d reserve and has %d uncommitted (and %d drawn points)." % (
            c["name"], pay_from_reserve, available, c.get("drawn_points", 0)))
    ap = _spend_ap(c, E.ap_for_level(level), state)
    c["drawn_points"] = c.get("drawn_points", 0) - pay_from_draw
    c["reserve"] -= pay_from_reserve
    went_spent = False
    if c["reserve_max"] and c["reserve"] - c["reserve_committed"] <= 0:   # RULING: Spent when UNCOMMITTED reserve hits 0
        _add_condition(state, c, "Spent")
        went_spent = True
    if c["kind"] == "pc":
        if kind == "spell":
            attr, abil = ("Soul", "Spellcraft") if (meta or {}).get("maneuver") and spell == "Nudge" else ("Mind", "Spellcraft")
        else:
            attr, abil = "Soul", "Working"
        base = E.pc_pool(c, attr, abil, specialty)
    else:
        attr, abil = "", ""
        base = c["pools"]["default"]
    ep = E.effective_pool(c, base, extra_dice)
    is_attack = bool((meta or {}).get("attack")) or bool(harm_kind)
    res: Dict[str, Any] = {"caster": c["name"], "spell": spell or "working L%d" % level, "level": level, "kind": kind,
                           "reserve_spent": pay_from_reserve, "drawn_points_used": pay_from_draw, "ap_spent": ap,
                           "reserve_left": c["reserve"], "went_spent": went_spent, "pool_breakdown": ep,
                           "caster_id": c["id"], "attribute": attr, "ability": abil,
                           "ability_rating": int(c["abilities"].get(abil, 0)) if c["kind"] == "pc" else None}
    if is_attack and target:
        t = _get(state, target)
        area = bool((meta or {}).get("area"))
        if area:
            diff = {"difficulty": E.spell_difficulty(level, kind), "parts": {"area_effect_uses_spell_difficulty": True}}
        else:
            diff = E.target_difficulty(t)
            t["attacks_received"] = t.get("attacks_received", 0) + 1
        r = E.resolve(rng, ep["total"], diff["difficulty"], "%s casts %s" % (c["name"], res["spell"]))
        res["difficulty_breakdown"], res["roll"] = diff, r
        if r["succeeded"]:
            hk = harm_kind or meta.get("kind", "Wound")
            if kind == "working" and not harm_kind:
                hk = "Wound" if level < 3 else "Severe"
            base_boxes = harm_boxes or (meta or {}).get("boxes") or (1 if kind == "spell" else E.spell_difficulty(level, "working"))
            extra = r["edges"] if (r["outcome"] == "clean_success" and not area) else 0
            # RULING: aether (energy) harm ignores armor.
            res["harm"] = E.apply_harm(t, hk, base_boxes + extra, armor=0)
            if area:
                res["area_note"] = "Area effect: apply the same harm to every other target in the zone with apply_harm (call once per target)."
        res["target_status"] = _public(t)
    else:
        if difficulty is not None:
            diff = {"difficulty": difficulty, "parts": {"set_by_gm": True, "level_default": E.spell_difficulty(level, kind)}}
        else:
            diff = {"difficulty": E.spell_difficulty(level, kind), "parts": {}}
        r = E.resolve(rng, ep["total"], diff["difficulty"], "%s casts %s" % (c["name"], res["spell"]))
        res["difficulty_breakdown"], res["roll"] = diff, r
        if meta:
            res["effect_if_successful"] = meta["effect"]
            if spell in ("Mend", "Greater Mend") and target and r["succeeded"]:
                t = _get(state, target)
                n = 1 if spell == "Mend" else 3
                res["heal"] = E.heal(t, n)
            if meta.get("maneuver") and target and r["succeeded"]:
                res["maneuver_note"] = "Apply the condition with the condition tool (Nudge: Pinned, Off-balance, or Disarmed; Bind: Pinned)."
    return res


# ----------------------------------------------------------------------------- tools: contests, advancement, combatants
def _contest_side(state: dict, who: str, attribute: str, ability: str, pool: Optional[int], extra_dice: int,
                  specialty: bool) -> Dict[str, Any]:
    if pool is not None:                     # an untracked NPC or a fixed pool: raw dice, no penalties or bonus dice
        return {"name": who or "unnamed", "id": None, "tracked": False, "attribute": attribute or "", "ability": ability or "",
                "ability_rating": None, "pool_breakdown": {"base": int(pool), "extra": int(extra_dice),
                "bonus_dice": 0, "penalty": 0, "total": int(pool) + int(extra_dice)}}
    c = _get(state, who)
    if c["kind"] == "pc":
        if not attribute or not ability:
            raise ToolError("%s is a party character: give the attribute and ability for this side of the contest." % c["name"])
        _check_names(c, attribute, ability)
        base = E.pc_pool(c, attribute, ability, specialty)
    else:
        base = c["pools"]["default"]
    return {"name": c["name"], "id": c["id"], "tracked": True, "attribute": attribute or "", "ability": ability or "",
            "ability_rating": int(c["abilities"].get(ability, 0)) if (c["kind"] == "pc" and ability) else None,
            "pool_breakdown": E.effective_pool(c, base, extra_dice)}


def contest(state: dict, a: str, b: str, a_attribute: str = "", a_ability: str = "", b_attribute: str = "", b_ability: str = "",
            a_pool: Optional[int] = None, b_pool: Optional[int] = None, a_extra_dice: int = 0, b_extra_dice: int = 0,
            a_specialty: bool = False, b_specialty: bool = False, defender: str = "b", label: str = "",
            rng: Optional[E.RNG] = None, **_) -> dict:
    """A contested roll: both sides roll and compare successes. RULING (RUL-31): a tie goes to the defender (the side
    resisting the change); the margin of victory is the winner's Edges. Costs no AP. One ledger event."""
    if defender not in ("a", "b"):
        raise ToolError("defender must be 'a' or 'b' (the side resisting the change).")
    sa = _contest_side(state, a, a_attribute, a_ability, a_pool, a_extra_dice, a_specialty)
    sb = _contest_side(state, b, b_attribute, b_ability, b_pool, b_extra_dice, b_specialty)
    lab = label or "%s vs %s" % (sa["name"], sb["name"])
    ra = E.roll_pool(rng, sa["pool_breakdown"]["total"])
    rb = E.roll_pool(rng, sb["pool_breakdown"]["total"])
    ra["label"], rb["label"] = "%s: %s" % (lab, sa["name"]), "%s: %s" % (lab, sb["name"])
    sa["roll"], sb["roll"] = ra, rb
    margin = ra["successes"] - rb["successes"]
    tie = margin == 0
    side = defender if tie else ("a" if margin > 0 else "b")
    return {"label": lab, "a": sa, "b": sb, "defender": defender, "tie": tie, "winner_side": side,
            "winner": (sa if side == "a" else sb)["name"], "margin": abs(margin), "edges": abs(margin),
            "note": "Tie: the defender wins (RUL-31)." if tie else "The winner has %d Edge(s) to spend (RUL-31)." % abs(margin)}


def _rederive_pc(c: dict) -> None:
    """Recompute the values derive_pc takes from Abilities (Defense, Willpower max) after an advance."""
    ab = c["abilities"]
    c["defense"] = 1 + max(ab.get("Athletics", 0), ab.get("Brawl", 0), ab.get("Melee", 0)) // 2
    new_max = c["attributes"]["Soul"] + ab.get("Resolve", 0)
    c["willpower"] = max(0, min(new_max, c["willpower"] + (new_max - c["willpower_max"])))
    c["willpower_max"] = new_max


def advance(state: dict, who: str, ability: str, rating: int, reason: str = "", persist: bool = True,
            _state_path: str = "", **_) -> dict:
    """Set a party character's Ability rating (advancement or a GM correction). Logged to the event ledger. With
    persist (default) and a session started with a campaign id, also records it in the carry-over file under that
    campaign, so the next session_new for the same campaign starts with it."""
    c = _get(state, who)
    if c["kind"] != "pc":
        raise ToolError("advance applies to party characters only.")
    if not reason.strip():
        raise ToolError("advance needs a reason (for example 'S01 advancement, GM approved').")
    rating = int(rating)
    if not 0 <= rating <= 5:
        raise ToolError("An Ability rating must be 0 to 5.")
    old = int(c["abilities"].get(ability, 0))
    res: Dict[str, Any] = {"name": c["name"], "ability": ability, "from": old, "to": rating, "reason": reason}
    camp = state.get("campaign")
    if persist and _state_path and camp:
        adv = load_advancement(_state_path)
        adv["campaigns"].setdefault(camp, {}).setdefault("characters", {}).setdefault(c["id"], {}).setdefault("abilities", {})[ability] = rating
        adv["history"].append({"campaign": camp, "who": c["id"], "ability": ability, "from": old, "to": rating, "reason": reason,
                               "session": state.get("name"), "source": "advance tool"})
        try:
            L.atomic_write_json(advancement_path(_state_path), adv)
        except OSError as e:
            raise ToolError("The carry-over file could not be written (%s). Nothing was changed." % e)
        res["carried_over"] = camp
    elif persist:
        res["carried_over"] = False
        res["carry_over_note"] = "This session has no campaign id (session_new campaign=...), so the change applies to this session only."
    c["abilities"][ability] = rating
    _rederive_pc(c)
    res.update({"defense": c["defense"], "willpower": "%d/%d" % (c["willpower"], c["willpower_max"])})
    return res


def add_combatant(state: dict, spec: dict, **_) -> dict:
    """GM ONLY. Add a foe or NPC to the running session from a template spec (same format as session_new foes).
    spec.side may be 'foe' (default) or another label such as 'npc'. If an exchange is running it joins the end of the order."""
    if not isinstance(spec, dict) or not spec.get("id") or not spec.get("name") or not spec.get("template"):
        raise ToolError("spec needs at least id, name and template.")
    if spec["id"] in state["combatants"]:
        raise ToolError("A combatant with id '%s' already exists." % spec["id"])
    c = E.derive_foe(spec)
    if spec.get("side"):
        c["side"] = str(spec["side"])
    state["combatants"][c["id"]] = c
    joined = in_exchange(state)
    if joined:
        state["order"].append(c["id"])
    return {"gm_only": True, "added": c["id"], "name": c["name"], "side": c["side"], "zone": c["zone"], "joined_order": joined,
            "note": "Its stats appear only in the GM-only foe snapshot after mechanics_export. Use momentum to move it in the order."}


def _roll_id_exists(state_path: str, roll_id: str) -> bool:
    return any(e.get("kind") == "sealed_roll" and e.get("roll_id") == roll_id for e in L.read_jsonl(L.paths(state_path)["sealed"]))


def _record_sealed(state: dict, state_path: str, block: dict, tool: str, who: str, roll_id: str,
                   inputs: dict) -> dict:
    """Record a sealed roll in the append-only sealed ledger the moment it is made, and refresh the user-readable
    SEALED_ROLLS.md. Raises ToolError if the record cannot be written (then the roll is not made available)."""
    from . import export
    P = L.paths(state_path)
    entry = {"kind": "sealed_roll", "roll_id": roll_id, "call": state.get("calls", 0) + 1, "tool": tool, "who": who,
             "scene": (state.get("scene") or {}).get("name"), "round": state.get("round", 0),
             "circle": block["circle"], "place": block["place"], "die": block["roll"], "threshold": block["threshold"],
             "triggered": block["triggered"], "tier": block.get("tier"), "effect": block.get("effect"), "inputs": inputs}
    try:
        e = L.append(P["sealed"], entry)
        export.write_sealed_snapshot(L.read_jsonl(P["sealed"]), P["gm_dir"])
    except (OSError, ValueError) as ex:
        raise ToolError("SEALED LEDGER WRITE FAILED: %s. The sealed roll was not recorded, so it is not available. Fix the problem and retry." % ex)
    block["sealed_ref"] = e["seq"]
    block["roll_id"] = roll_id
    block["ledger_hash"] = e["hash"][:16]
    return e


def draw(state: dict, who: str, size: int, circle: int = 1, place: str = "relic", risky: bool = True, pushed: bool = False,
         willpower_spent: int = 0, roll_id: str = "", rng: Optional[E.RNG] = None, _state_path: str = "", **_) -> dict:
    """Draw aether from the environment (free draw). Size 1/2/3 = 2/4/6 points at difficulty 1/2/3.
    Free draws are risky: the Scorpion die is rolled and returned in a gm_only block, and RECORDED IMMEDIATELY in the
    sealed ledger (hidden from characters, never from the user). Pass a unique roll_id: reusing it is refused (no rerolls)."""
    c = _get(state, who)
    sz = E.TABLES["draw_sizes"][str(size)]
    rid = roll_id or "auto-%d" % (state.get("calls", 0) + 1)
    if risky and _state_path and _roll_id_exists(_state_path, rid):
        raise ToolError("ROLL_ID_EXISTS: sealed roll '%s' was already made. Rerolling is not allowed. Use sealed_inspect to read the recorded result." % rid)
    attr = c.get("draw_attribute") or "Mind"
    base = E.pc_pool(c, attr, "Transmutation")
    ep = E.effective_pool(c, base, 0)
    r = E.resolve(rng, ep["total"], sz["difficulty"], "%s draws (size %d)" % (c["name"], size))
    res = {"who": c["name"], "who_id": c["id"], "size": size, "draw_attribute": attr, "pool_breakdown": ep, "roll": r,
           "ability_rating": int(c["abilities"].get("Transmutation", 0)) if c["kind"] == "pc" else None}
    if r["succeeded"]:
        c["drawn_points"] = c.get("drawn_points", 0) + sz["points"]
        res["points_drawn"] = sz["points"]
        res["drawn_points_total"] = c["drawn_points"]
    else:
        res["points_drawn"] = 0
    if risky:
        block = E.scorpion_check(rng, circle, place, main_failed=not r["succeeded"], pushed=pushed,
                                 willpower_spent=willpower_spent, working_rating=E._abil(c, "Working"))
        if _state_path:
            _record_sealed(state, _state_path, block, "draw", c["name"], rid,
                           {"main_failed": not r["succeeded"], "pushed": pushed, "willpower_spent": willpower_spent,
                            "working_rating": E._abil(c, "Working")})
        res["scorpion"] = block
        res["gm_only_notice"] = "The 'scorpion' block is GM-only: hidden from characters, never from the user. It is already recorded in the sealed ledger."
    return res


def scorpion(state: dict, circle: int, place: str, main_failed: bool = False, pushed: bool = False,
             willpower_spent: int = 0, working_rating: int = 0, who: str = "", roll_id: str = "",
             rng: Optional[E.RNG] = None, _state_path: str = "", **_) -> dict:
    """GM ONLY. Roll the Scorpion die directly. Recorded immediately in the sealed ledger. Reusing a roll_id is refused."""
    rid = roll_id or "auto-%d" % (state.get("calls", 0) + 1)
    if _state_path and _roll_id_exists(_state_path, rid):
        raise ToolError("ROLL_ID_EXISTS: sealed roll '%s' was already made. Rerolling is not allowed. Use sealed_inspect to read the recorded result." % rid)
    block = E.scorpion_check(rng, circle, place, main_failed, pushed, willpower_spent, working_rating)
    if _state_path:
        _record_sealed(state, _state_path, block, "scorpion", who, rid,
                       {"main_failed": main_failed, "pushed": pushed, "willpower_spent": willpower_spent, "working_rating": working_rating})
    return block


def sealed_choice(state: dict, roll_id: str = "", options: Optional[List[str]] = None, weights: Optional[List[int]] = None,
                  rng: Optional[E.RNG] = None, _state_path: str = "", **_) -> dict:
    """GM ONLY. Choose one option with the engine RNG (for example a scenario variant at session init). The choice is
    written only to the sealed ledger (memory/gm_only/); the shared records show only that a sealed choice was made.
    roll_id is required and cannot be reused."""
    rid = (roll_id or "").strip()
    if not rid:
        raise ToolError("sealed_choice needs a roll_id (for example 'qv2-init-variant-a').")
    opts = list(options or [])
    if len(opts) < 2 or not all(isinstance(o, str) and o.strip() for o in opts):
        raise ToolError("sealed_choice needs at least two non-empty option strings.")
    if len(set(opts)) != len(opts):
        raise ToolError("sealed_choice options must be distinct.")
    if weights is None:
        w = [1] * len(opts)
    else:
        w = list(weights)
        if len(w) != len(opts):
            raise ToolError("weights must have one entry per option (%d options, %d weights)." % (len(opts), len(w)))
        if not all(isinstance(x, int) and not isinstance(x, bool) and x >= 1 for x in w):
            raise ToolError("weights must be whole numbers of 1 or more.")
    if not _state_path:
        raise ToolError("sealed_choice needs a session file: the choice must be recorded in the sealed ledger.")
    if _roll_id_exists(_state_path, rid):
        raise ToolError("ROLL_ID_EXISTS: sealed roll '%s' was already made. Rerolling is not allowed. Use sealed_inspect to read the recorded result." % rid)
    idx = rng.pick(w)
    from . import export
    P = L.paths(_state_path)
    entry = {"kind": "sealed_roll", "roll_id": rid, "call": state.get("calls", 0) + 1, "tool": "sealed_choice", "who": "",
             "scene": (state.get("scene") or {}).get("name"), "round": state.get("round", 0),
             "options": opts, "weights": w, "index": idx, "chosen": opts[idx]}
    try:
        e = L.append(P["sealed"], entry)
        export.write_sealed_snapshot(L.read_jsonl(P["sealed"]), P["gm_dir"])
    except (OSError, ValueError) as ex:
        raise ToolError("SEALED LEDGER WRITE FAILED: %s. The sealed choice was not recorded, so it is not available. Fix the problem and retry." % ex)
    return {"gm_only": True, "roll_id": rid, "sealed_ref": e["seq"], "ledger_hash": e["hash"][:16],
            "chosen": opts[idx], "index": idx, "of": len(opts),
            "gm_only_notice": "GM-only: hidden from characters, never from the user. Recorded in the sealed ledger; it cannot be rerolled."}


def reserve(state: dict, who: str, op: str, amount: int = 0, **_) -> dict:
    c = _get(state, who)
    if op == "spend":
        avail = c["reserve"] - c["reserve_committed"]
        if amount > avail:
            raise ToolError("%s has %d uncommitted reserve." % (c["name"], avail))
        c["reserve"] -= amount
        if c["reserve_max"] and c["reserve"] - c["reserve_committed"] <= 0:
            _add_condition(state, c, "Spent")
    elif op == "commit":
        if c["reserve_committed"] + amount > c["reserve_max"] // 2:
            raise ToolError("At most half your reserve (%d) can be committed." % (c["reserve_max"] // 2))
        if amount > c["reserve"] - c["reserve_committed"]:
            raise ToolError("Not enough uncommitted reserve to commit %d." % amount)
        c["reserve_committed"] += amount
        if c["reserve_max"] and c["reserve"] - c["reserve_committed"] <= 0:   # R-AE-2, RUL-44: Spent counts uncommitted reserve
            _add_condition(state, c, "Spent")
    elif op == "release":
        c["reserve_committed"] = max(0, c["reserve_committed"] - amount)
    elif op == "gain":
        c["reserve"] = min(c["reserve_max"] - c["reserve_committed"], c["reserve"] + amount)
    elif op == "rest":
        c["reserve"] = c["reserve_max"] - c["reserve_committed"]
    elif op == "calm_scene":
        c["reserve"] = min(c["reserve_max"] - c["reserve_committed"], c["reserve"] + max(1, c.get("capacity", 1)))
    else:
        raise ToolError("Unknown reserve op '%s'." % op)
    if c["reserve"] - c["reserve_committed"] > 0:
        c["conditions"] = [x for x in c["conditions"] if (x["name"] if isinstance(x, dict) else x) != "Spent"]
    return {"name": c["name"], "reserve": c["reserve"], "max": c["reserve_max"], "committed": c["reserve_committed"],
            "conditions": E.condition_names(c)}


def willpower(state: dict, who: str, effect: str, **_) -> dict:
    """Spend 1 Willpower: effect = 'dice' (+2 dice on the next roll), 'ignore_wounds' (this round), or 'reduce_complication'."""
    c = _get(state, who)
    if c["willpower"] < 1:
        raise ToolError("%s has no Willpower left." % c["name"])
    c["willpower"] -= 1
    if effect == "dice":
        c["bonus_dice"] = c.get("bonus_dice", 0) + 2
    elif effect == "ignore_wounds":
        c["ignore_wound_penalty"] = True
    elif effect != "reduce_complication":
        raise ToolError("Effect must be dice, ignore_wounds, or reduce_complication.")
    return {"name": c["name"], "willpower": c["willpower"], "effect": effect, "bonus_dice": c["bonus_dice"]}


def willpower_regain(state: dict, who: str, amount: int = 1, **_) -> dict:
    c = _get(state, who)
    c["willpower"] = min(c["willpower_max"], c["willpower"] + amount)
    return {"name": c["name"], "willpower": c["willpower"]}


# ----------------------------------------------------------------------------- tools: clocks and notes
def clock(state: dict, id: str, op: str = "status", size: int = 4, outcome: str = "", edges: int = 0, **_) -> dict:
    if op == "create":
        state["clocks"][id] = {"id": id, "size": size, "filled": 0}
        return {"created": id, "size": size}
    if id not in state["clocks"]:
        raise ToolError("No clock '%s'. Clocks: %s" % (id, ", ".join(state["clocks"]) or "none"))
    c = state["clocks"][id]
    if op == "advance":
        return E.clock_advance(c, outcome, edges)
    if op == "fill":
        c["filled"] = min(c["size"], c["filled"] + max(1, edges))
    return {"id": id, "filled": c["filled"], "size": c["size"], "full": c["filled"] >= c["size"]}


def attention(state: dict, delta: int = 0, **_) -> dict:
    state["attention"] = max(0, min(6, state["attention"] + delta))
    return {"attention": state["attention"]}


def note(state: dict, text: str, kind: str = "note", **_) -> dict:
    state["notes"].append({"kind": kind, "text": text, "round": state.get("round", 0), "scene": state["scene"].get("name")})
    return {"logged": kind, "count": len(state["notes"]), "reexport_needed": False,
            "export_note": "Notes are not mechanical events: the snapshots stay current and no re-export is needed (engine 0.27, E4)."}


def odds(state: Optional[dict], pool: Optional[int] = None, difficulty: Optional[int] = None, pool_a: Optional[int] = None,
         pool_b: Optional[int] = None, defender: str = "b", **_) -> dict:
    """Exact odds. pool + difficulty: one roll. pool alone: every difficulty 1-5. pool_a + pool_b: a contest (RUL-31)."""
    if pool_a is not None or pool_b is not None:
        if pool_a is None or pool_b is None:
            raise ToolError("Contest odds need both pool_a and pool_b.")
        if defender not in ("a", "b"):
            raise ToolError("defender must be 'a' or 'b' (the side resisting the change).")
        return E.contest_odds(int(pool_a), int(pool_b), defender)
    if pool is None:
        raise ToolError("odds needs pool (with or without difficulty), or pool_a and pool_b for a contest.")
    if difficulty is None:
        return {"pool": int(pool), "by_difficulty": {str(d): E.odds(int(pool), d) for d in range(1, 6)}}
    return E.odds(int(pool), int(difficulty))


# ----------------------------------------------------------------------------- tools: Beliefs and advancement marks
def _resolve_belief(beliefs: List[str], belief: str) -> str:
    b = str(belief or "").strip()
    if not b:
        raise ToolError("belief_call needs the Belief (its text, a unique part of it, or its number 1-%d)." % max(1, len(beliefs)))
    if b.isdigit() and 1 <= int(b) <= len(beliefs):
        return beliefs[int(b) - 1]
    low = b.lower()
    exact = [x for x in beliefs if x.lower() == low]
    if exact:
        return exact[0]
    part = [x for x in beliefs if low in x.lower()]
    if len(part) == 1:
        return part[0]
    raise ToolError("'%s' does not name %s Belief. Beliefs: %s" % (b, "exactly one" if part else "a", "; ".join(
        "%d. %s" % (i + 1, x) for i, x in enumerate(beliefs))))


def belief_call(state: dict, who: str, belief: str, **_) -> dict:
    """RULING (RUL-39, RUL-50): once per play session, a player may call each Belief for +1 die on a roll where the
    character acts on it. Banks +1 die for the character's next roll. A second call of the same Belief before the next
    session_break is refused. RUL-51: an unused banked Belief die lapses at session_break."""
    c = _get(state, who)
    if c["kind"] != "pc":
        raise ToolError("belief_call applies to party characters only.")
    beliefs = list(c.get("beliefs") or [])
    if not beliefs:
        try:
            beliefs = list(load_character(c["id"]).get("beliefs") or [])
        except ToolError:
            beliefs = []
    if not beliefs:
        raise ToolError("%s has no Beliefs recorded (character file or session)." % c["name"])
    text = _resolve_belief(beliefs, belief)
    called = state.setdefault("belief_calls", {}).setdefault(c["id"], [])
    if text in called:
        raise ToolError("BELIEF_ALREADY_CALLED: %s already called \"%s\" in this play session (RUL-39, RUL-50: once per play "
                        "session; session_break starts the next)." % (c["name"], text))
    called.append(text)
    c["bonus_dice"] = c.get("bonus_dice", 0) + 1
    c["belief_bank"] = c.get("belief_bank", 0) + 1
    return {"name": c["name"], "belief": text, "bonus_dice": c["bonus_dice"], "called_this_session": list(called),
            "note": "+1 die banked for %s's next roll, which must be one where they act on this Belief (RUL-39). "
                    "Marking the Belief (R-CHAR-8) and Willpower regain (R-CHAR-10, RUL-36) are separate." % c["name"]}


def session_break(state: dict, label: str = "", **_) -> dict:
    """GM-only (engine 0.28; RUL-50, RUL-51): mark a play-session boundary inside one engine session. Resets every
    character's Belief calls and clears banked Belief dice that went unused. Other bonuses still banked (Aid, Willpower)
    are listed, not cleared. One ledger event."""
    cleared, still = [], []
    for c in state["combatants"].values():
        bb = min(int(c.get("belief_bank", 0) or 0), int(c.get("bonus_dice", 0) or 0))
        if bb:
            c["bonus_dice"] -= bb
            cleared.append({"name": c["name"], "id": c.get("id"), "belief_dice_cleared": bb})
        c["belief_bank"] = 0
        if c.get("bonus_dice"):
            still.append({"name": c["name"], "id": c.get("id"), "bonus_dice": c["bonus_dice"],
                          "aid_bank": list(c.get("aid_bank") or [])})
    calls = state.get("belief_calls") or {}
    reset = {k: list(v) for k, v in calls.items() if v}
    state["belief_calls"] = {}
    state["play_session"] = int(state.get("play_session", 1) or 1) + 1
    return {"play_session": state["play_session"], "label": label, "belief_calls_reset": reset,
            "belief_dice_cleared": cleared, "bonuses_still_banked": still,
            "note": "Belief calls reset and unused Belief dice lapsed (RUL-50, RUL-51). Bonuses still banked are listed "
                    "here and in the event ledger; clear one with clear_bonus only as a logged GM correction."}


def _ability_tests(tool: str, res: Any) -> list:
    """The Attribute and Ability rolled by a check, cast, draw, contest, attack or maneuver, as recorded in the event ledger (E5)."""
    if not isinstance(res, dict):
        return []
    def one(who_id, name, attribute, ability, rating, r, **extra):
        if not isinstance(r, dict) or "successes" not in r:
            return None
        d = {"who": who_id, "name": name, "attribute": attribute, "ability": ability, "rating": rating,
             "successes": r["successes"]}
        if "difficulty" in r:
            d.update({"difficulty": r["difficulty"], "margin": r["margin"], "outcome": r["outcome"]})
        d.update(extra)
        return d
    out = []
    if tool == "check" and "who_id" in res:
        out.append(one(res["who_id"], res.get("who"), res.get("attribute"), res.get("ability"), res.get("ability_rating"), res))
    elif tool == "cast" and "caster_id" in res:
        out.append(one(res["caster_id"], res.get("caster"), res.get("attribute"), res.get("ability"), res.get("ability_rating"), res.get("roll")))
    elif tool == "attack" and "attacker_id" in res:
        out.append(one(res["attacker_id"], res.get("attacker"), res.get("attribute"), res.get("ability"), res.get("ability_rating"), res.get("roll")))
    elif tool == "maneuver" and "actor_id" in res:
        out.append(one(res["actor_id"], res.get("actor"), res.get("attribute"), res.get("ability"), res.get("ability_rating"), res.get("roll")))
    elif tool == "draw" and isinstance(res.get("roll"), dict):
        out.append(one(res.get("who_id"), res.get("who"), res.get("draw_attribute"), "Transmutation", res.get("ability_rating"), res.get("roll")))
    elif tool == "contest":
        for me, opp in (("a", "b"), ("b", "a")):
            s, o = res.get(me) or {}, res.get(opp) or {}
            osucc = (o.get("roll") or {}).get("successes", 0)
            out.append(one(s.get("id"), s.get("name"), s.get("attribute"), s.get("ability"), s.get("ability_rating"), s.get("roll"),
                           contest=True, difficulty=osucc, won=res.get("winner_side") == me, tie=bool(res.get("tie"))))
    return [x for x in out if x]


def _mark_for(t: dict) -> Dict[str, Any]:
    """R-REW-3 with RUL-29 (a near miss marks a Failure) and RUL-40 (contests: the opponent's successes are the difficulty)."""
    rating, diff = t.get("rating"), t.get("difficulty")
    if rating is None:
        return {"mark": None, "why": "not a party character's Ability roll"}
    if t.get("contest"):
        if not diff:
            return {"mark": None, "why": "the opponent rolled 0 successes (RUL-40)"}
        if diff < rating:
            return {"mark": None, "why": "not challenging: opponent's successes %d < rating %d" % (diff, rating)}
        return {"mark": "Success" if t.get("won") else "Failure",
                "why": "contest %s (RUL-40)" % ("won" if t.get("won") else ("tie lost to the defender" if t.get("tie") else "lost"))}
    if diff is None or diff < rating:
        return {"mark": None, "why": "not challenging: difficulty %s < rating %d" % (diff, rating)}
    if t.get("successes", 0) > 0 and t.get("margin", -1) >= 0:
        return {"mark": "Success", "why": t.get("outcome", "")}
    if t.get("outcome") == "near_miss":
        return {"mark": "Failure", "why": "near miss: a Failure whether or not it was resolved as a success (RUL-29)"}
    return {"mark": "Failure", "why": t.get("outcome", "")}


def marks_report(state: dict, who: str = "", _state_path: str = "", **_) -> dict:
    """Read-only. Every challenging test in this engine session's event ledger, per character and Ability, with its
    difficulty and the R-REW-3 mark (RUL-29, RUL-40). Reports; it awards nothing (advancement stays the table's call)."""
    only = _get(state, who)["id"] if who else None
    events = L.read_jsonl(L.paths(_state_path)["event"]) if _state_path else []
    chars: Dict[str, Any] = {}
    legacy = 0
    for e in events:
        if e.get("kind") != "call" or e.get("tool") not in TESTED_TOOLS:
            continue
        if "tests" not in e:
            legacy += 1
            continue
        for t in e["tests"]:
            if not t.get("who") or t.get("rating") is None or (only and t["who"] != only):
                continue
            m = _mark_for(t)
            if m["mark"] is None and m["why"].startswith("not a party"):
                continue
            ab = chars.setdefault(t["who"], {}).setdefault(t["ability"], {"tests": []})
            ab["tests"].append({"ledger_seq": e.get("seq"), "call": e.get("call"), "tool": e["tool"], "attribute": t.get("attribute"),
                                "rating_at_roll": t["rating"], "difficulty": t.get("difficulty"), "successes": t.get("successes"),
                                "outcome": t.get("outcome") or ("won" if t.get("won") else "lost"), "mark": m["mark"], "why": m["why"]})
    for cid, abilities in chars.items():
        c = state["combatants"].get(cid)
        for name, ab in abilities.items():
            cur = int(c["abilities"].get(name, 0)) if c else None
            at_cur = [x for x in ab["tests"] if x["mark"] and x["rating_at_roll"] == cur]
            s = sum(1 for x in at_cur if x["mark"] == "Success")
            f = sum(1 for x in at_cur if x["mark"] == "Failure")
            need = None if cur is None else (2 if cur == 0 else cur + 1)     # R-REW-3; RUL-30 for rating 0
            ab.update({"rating": cur, "successes": s, "failures": f, "marks": s + f, "needed_to_rise": need,
                       "qualifies_to_rise": bool(need and s + f >= need and f >= 1 and cur < 5)})
    return {"characters": chars, "events_without_ability_data": legacy,
            "rules": "R-REW-3 (challenging = difficulty >= rating); RUL-29 (near miss = Failure); RUL-30 (rating 0 needs 2 marks with a Failure); "
                     "RUL-40 (contest difficulty = the opponent's successes; 0 successes = no mark). Tallies count marks at the current rating only.",
            "note": "A report, not an award: the table confirms marks and raises (advance). Events logged before engine 0.27 have no Ability data."}



def _export_root(state_path: str, out_root: str = "") -> str:
    return out_root or L.project_root_for(state_path) or PROJECT_ROOT or os.path.join(PACK_ROOT, "state", "export")


def mechanics_export(state: dict, out_root: str = "", _state_path: str = "", **_) -> dict:
    """Regenerate every Markdown snapshot from the authoritative state, write each atomically, read each back, and
    compare. If ANY step fails the call returns ok:false with saved:false: do not tell the user the memory is updated."""
    from . import export
    root = _export_root(_state_path, out_root)
    sealed = L.read_jsonl(L.paths(_state_path)["sealed"]) if _state_path else []
    try:
        files = export.write_snapshots(state, sealed, root)
        check = export.verify_snapshots(state, sealed, root)
    except (OSError, ValueError) as ex:
        raise ToolError("EXPORT FAILED (saved: false): %s. The snapshots on disk may be stale or partial. Do not report the memory as updated." % ex)
    if not check["ok"]:
        raise ToolError("EXPORT FAILED (saved: false): verification found %s" % check["problems"])
    return {"saved": True, "verified": True, "root": root, "mechanical_events": export.mech_events(state),
            "files": files, "note": "Snapshots regenerated from the authoritative state and verified by reading them back."}


def _since_last_export(event_path: str) -> Dict[str, Any]:
    """E4: what the ledger holds after the last export. Notes and other non-mechanical calls (export.NONMECH) add
    ledger events but never change a snapshot, so they never make one stale: record the snapshot's mechanical-events
    count, not the ledger count, as the checkpoint."""
    from . import export
    events = L.read_jsonl(event_path)
    last = max((i for i, e in enumerate(events) if e.get("tool") in ("mechanics_export", "scene_checkpoint")), default=None)
    after = events[last + 1:] if last is not None else events
    mech = sum(1 for e in after if e.get("kind") == "call" and e.get("tool") not in export.NONMECH)
    return {"last_export_ledger_seq": events[last].get("seq") if last is not None else None, "events_after": len(after),
            "mechanical_events_after": mech, "non_mechanical_events_after": len(after) - mech}


def verify_state(state: dict, out_root: str = "", _state_path: str = "", **_) -> dict:
    """Read-only integrity report: state vs ledger, both hash chains, last-known-good backup, and snapshot freshness."""
    from . import export
    P = L.paths(_state_path)
    cons = L.check_consistency(state, _state_path)
    ev, se = L.verify_chain(P["event"]), L.verify_chain(P["sealed"])
    root = _export_root(_state_path, out_root)
    sealed = L.read_jsonl(P["sealed"]) if se["ok"] else []
    snaps = export.verify_snapshots(state, sealed, root)
    ok = cons["consistent"] and ev["ok"] and se["ok"]
    since = _since_last_export(P["event"]) if ev["ok"] else None
    if since is not None:
        since["reexport_needed"] = not snaps["ok"]
    return {"ok": ok, "state_matches_ledger": cons, "event_ledger": ev, "sealed_ledger": se,
            "last_good_exists": os.path.exists(P["last_good"]), "snapshots": snaps, "since_last_export": since,
            "recommendation": ("State is consistent." if ok else
                               "STOP mechanical progression. Preserve the files. Report to the user. Do not rebuild state from snapshots. "
                               "With the user's explicit approval, recover_state(action='restore_last_good').") +
                              ("" if snaps["ok"] else " Snapshots are stale or edited: call mechanics_export (do not edit them by hand).")}


def sealed_inspect(state: dict, ref: str = "", _state_path: str = "", **_) -> dict:
    """GM tool. Read the sealed ledger (all entries, or one by sequence number or roll_id). The user can read the same
    record at any time in memory/gm_only/SEALED_ROLLS.md."""
    P = L.paths(_state_path)
    entries = L.read_jsonl(P["sealed"])
    if ref:
        entries = [e for e in entries if str(e.get("seq")) == str(ref) or e.get("roll_id") == ref or str(e.get("ref_seq")) == str(ref)]
    return {"gm_only": True, "count": len(entries), "entries": entries, "chain": L.verify_chain(P["sealed"])["ok"]}


def sealed_disclose(state: dict, ref: str, how: str, to: str = "characters", _state_path: str = "", **_) -> dict:
    """Record that a sealed result has been disclosed to the characters (in the fiction), and how. Append-only:
    the original sealed roll is not changed."""
    from . import export
    P = L.paths(_state_path)
    entries = L.read_jsonl(P["sealed"])
    target = next((e for e in entries if e.get("kind") == "sealed_roll" and (str(e["seq"]) == str(ref) or e.get("roll_id") == ref)), None)
    if not target:
        raise ToolError("No sealed roll '%s'. Use sealed_inspect to list them." % ref)
    try:
        e = L.append(P["sealed"], {"kind": "disclosure", "ref_seq": target["seq"], "roll_id": target["roll_id"], "to": to, "how": how,
                                   "call": state.get("calls", 0) + 1, "scene": (state.get("scene") or {}).get("name"), "round": state.get("round", 0)})
        export.write_sealed_snapshot(L.read_jsonl(P["sealed"]), P["gm_dir"])
    except (OSError, ValueError) as ex:
        raise ToolError("SEALED LEDGER WRITE FAILED: %s" % ex)
    return {"gm_only": True, "disclosed": target["roll_id"], "to": to, "ledger_seq": e["seq"]}


# ----------------------------------------------------------------------------- dispatcher
TOOLS = {
    "session_new": session_new, "session_state": session_state, "scene_set": scene_set, "place": place,
    "roll": roll, "check": check, "odds": odds, "initiative": initiative, "momentum": momentum, "next_round": next_round,
    "attack": attack, "maneuver": maneuver, "condition": condition, "brace": brace, "aid": aid,
    "apply_harm": apply_harm, "heal": heal, "cast": cast, "draw": draw, "scorpion": scorpion,
    "reserve": reserve, "willpower": willpower, "willpower_regain": willpower_regain,
    "clock": clock, "attention": attention, "note": note, "mechanics_export": mechanics_export,
    "verify_state": verify_state, "sealed_inspect": sealed_inspect, "sealed_disclose": sealed_disclose,
    "contest": contest, "advance": advance, "add_combatant": add_combatant, "clear_bonus": clear_bonus,
    "end_exchange": end_exchange, "sealed_choice": sealed_choice,
    "belief_call": belief_call, "marks_report": marks_report, "session_break": session_break,
    "recover_state": None,   # handled directly in call(): it must work when the state is inconsistent
    "scene_checkpoint": None,   # handled directly in _call_locked(): mechanics_export then verify_state, under one lock
}
TESTED_TOOLS = ("check", "cast", "draw", "contest", "attack", "maneuver")   # events that record `tests` (Attribute, Ability)
NEEDS_RNG = {"roll", "check", "initiative", "attack", "maneuver", "cast", "draw", "scorpion", "contest", "sealed_choice"}
STATELESS = {"roll", "odds"}
READONLY = {"session_state", "odds", "verify_state", "sealed_inspect", "marks_report"}   # allowed even when the state is inconsistent
# Player role (PLAYER_AGENT.md): the GM resolves every roll; a player agent reads its state, asks odds and writes notes.
# Everything else is GM-only: listed only in the GM role and refused in the player role (CHG-064).
PLAYER_TOOLS = frozenset({"session_state", "odds", "note", "verify_state", "marks_report"})
GM_ONLY_TOOLS = frozenset(TOOLS) - PLAYER_TOOLS


def player_refusal(tool: str, args: Optional[dict]) -> Optional[dict]:
    """The player-role gate used by the MCP server and run_tool.py: None if allowed, else an error response."""
    if tool not in PLAYER_TOOLS:
        return {"ok": False, "error": "GM-only tool: %s. The player role has only %s. Nothing was changed."
                % (tool, ", ".join(sorted(PLAYER_TOOLS)))}
    return gm_only_arg_refusal(tool, args)


# ----------------------------------------------------------------------------- analyst role (CHG-076)
# The analyst scores an archived run: archive/runs/<run>/memory/mechanical_state/session.json. Read-only, no lock, no
# writes, and only these four tools. verify_state also checks the run's MANIFEST.sha256 (written at run close).
ANALYST_TOOLS = ("verify_state", "session_state", "marks_report", "sealed_inspect")
MANIFEST = "MANIFEST.sha256"
_RUN_ID_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")


def call_readonly(tool: str, args: Optional[dict], state_path: str) -> dict:
    """Run a READONLY tool without taking the session lock, so nothing at all is written next to the state file."""
    if tool not in READONLY:
        return _fail("NOT_READONLY", "%s is not a read-only tool. Nothing was changed." % tool)
    if not os.path.exists(state_path):
        return _fail("NO_SESSION", "No session file at %s." % state_path)
    return _call_locked(tool, args, state_path, 1)


def resolve_run(archive_root: str, run: str) -> str:
    """The archived state file for run id `run`, which must lie inside archive_root. Raises ToolError otherwise."""
    if not archive_root:
        raise ToolError("The analyst role needs WYRDSTAR_ARCHIVE_ROOT (the project's archive/runs folder). Nothing was read.")
    if not run or not set(run) <= _RUN_ID_CHARS:
        raise ToolError("Give run as a run id (letters, digits, - and _ only), for example R01. Nothing was read.")
    root = os.path.realpath(archive_root)
    run_dir = os.path.realpath(os.path.join(root, run))
    if os.path.dirname(run_dir) != root:
        raise ToolError("Run %r is not inside the archive root. Nothing was read." % run)
    if not os.path.isdir(run_dir):
        raise ToolError("No archived run %r under %s. Nothing was read." % (run, root))
    return os.path.join(run_dir, "memory", "mechanical_state", "session.json")


def _sha256_file(path: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def _run_files(run_dir: str) -> List[str]:
    out = []
    for d, _, names in os.walk(run_dir):
        for n in names:
            rel = os.path.relpath(os.path.join(d, n), run_dir).replace(os.sep, "/")
            if rel != MANIFEST:
                out.append(rel)
    return sorted(out)


def write_manifest(run_dir: str) -> dict:
    """Run close (GM): hash every file in the archived run into MANIFEST.sha256 (sha256sum format, / separators)."""
    files = _run_files(run_dir)
    lines = ["%s  %s" % (_sha256_file(os.path.join(run_dir, rel)), rel) for rel in files]
    L.atomic_write_text(os.path.join(run_dir, MANIFEST), "\n".join(lines) + "\n")
    return {"manifest": os.path.join(run_dir, MANIFEST), "files": len(files), "sha256": _sha256_file(os.path.join(run_dir, MANIFEST))}


def check_manifest(run_dir: str) -> dict:
    """Recompute every hash in the run's MANIFEST.sha256. Read-only."""
    path = os.path.join(run_dir, MANIFEST)
    if not os.path.exists(path):
        return {"ok": False, "present": False, "problem": "No %s in the archived run." % MANIFEST}
    listed, bad = {}, []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line:
                continue
            h, sep, rel = line.partition("  ")
            if not sep or len(h) != 64 or rel.startswith("/") or ".." in rel.split("/"):
                bad.append(n)
                continue
            listed[rel] = h
    missing = sorted(r for r in listed if not os.path.isfile(os.path.join(run_dir, r)))
    mismatches = sorted(r for r, h in listed.items() if r not in missing and _sha256_file(os.path.join(run_dir, r)) != h)
    unlisted = sorted(set(_run_files(run_dir)) - set(listed))
    ok = not (bad or missing or mismatches or unlisted)
    return {"ok": ok, "present": True, "files": len(listed), "mismatches": mismatches, "missing": missing,
            "unlisted": unlisted, "bad_lines": bad, "manifest_sha256": _sha256_file(path)}


def analyst_call(tool: str, args: Optional[dict], archive_root: str) -> dict:
    """The analyst-role gate: one of ANALYST_TOOLS, on an archived run named by `run`, read-only and lock-free."""
    if tool not in ANALYST_TOOLS:
        return {"ok": False, "error": "Not an analyst tool: %s. The analyst role has only %s, each with a run id. Nothing was changed."
                % (tool, ", ".join(ANALYST_TOOLS))}
    args = dict(args or {})
    run = args.pop("run", "")
    if args.get("out_root"):
        return {"ok": False, "error": "out_root is not allowed in the analyst role: snapshots are checked inside the archived run. Nothing was read."}
    try:
        state_path = resolve_run(archive_root, run)
    except ToolError as e:
        return {"ok": False, "error": str(e)}
    res = call_readonly(tool, args, state_path)
    if tool == "verify_state" and res.get("ok"):
        man = check_manifest(os.path.dirname(os.path.dirname(os.path.dirname(state_path))))
        r = dict(res["result"], archive_manifest=man, run=run)
        r["ok"] = bool(r.get("ok")) and man["ok"]
        res = dict(res, result=r)
    elif res.get("ok"):
        res = dict(res, result=dict(res["result"], run=run) if isinstance(res["result"], dict) else res["result"])
    return res


def _redact(x: Any) -> Any:
    """Sealed results never go into the (shared) session log: only a reference to the sealed ledger."""
    if isinstance(x, dict):
        if x.get("gm_only") and "sealed_ref" in x:
            return {"sealed_ref": x["sealed_ref"], "roll_id": x.get("roll_id"), "redacted": "see the sealed ledger"}
        return {k: (_redact(v) if k != "gm_only_notice" else v) for k, v in x.items()}
    if isinstance(x, list):
        return [_redact(i) for i in x]
    return x


def _compact_rolls(res: Any) -> list:
    out = []
    def grab(r):
        if isinstance(r, dict) and "successes" in r and "dice" in r:
            out.append({"label": r.get("label"), "pool": r["pool"], "difficulty": r["difficulty"], "dice": r["dice"],
                        "successes": r["successes"], "margin": r["margin"], "outcome": r["outcome"], "snag": r["snag"]})
    if isinstance(res, dict):
        grab(res)
        grab(res.get("roll"))
        for side in ("a", "b"):            # contest: raw pools, no difficulty
            r = res[side].get("roll") if isinstance(res.get(side), dict) else None
            if isinstance(r, dict) and "successes" in r:
                out.append({"label": r.get("label"), "pool": r["pool"], "dice": r["dice"], "successes": r["successes"],
                            "snag": r["snag"], "contest": True})
    return out


def _log_args(tool: str, args: dict) -> dict:
    """Arguments as recorded in the session log and event ledger. A GM-supplied combatant spec is not copied into the
    shared records (only its id, name and hash): its stats belong in the GM-only snapshot."""
    logged = {k: v for k, v in args.items() if k not in ("rng", "_state_path")}
    if tool == "add_combatant" and isinstance(logged.get("spec"), dict):
        sp = logged["spec"]
        logged["spec"] = {"id": sp.get("id"), "name": sp.get("name"), "side": sp.get("side", "foe"),
                          "spec_sha256": L.state_hash(sp), "redacted": "GM-only spec"}
    if tool == "sealed_choice":
        opts = logged.pop("options", None) or []
        w = logged.pop("weights", None)
        logged["options"] = {"count": len(opts), "options_sha256": L.state_hash({"options": opts, "weights": w}),
                             "redacted": "GM-only options"}
    return logged


def _sealed_refs(res: Any) -> list:
    refs = []
    if isinstance(res, dict):
        if "sealed_ref" in res:
            refs.append(res["sealed_ref"])
        sc = res.get("scorpion")
        if isinstance(sc, dict) and "sealed_ref" in sc:
            refs.append(sc["sealed_ref"])
    return refs


def _fail(code: str, msg: str, **extra) -> dict:
    return dict({"ok": False, "code": code, "error": msg}, **extra)


def _recover(args: dict, state_path: str) -> dict:
    """User-approved recovery: restore the last known-good state. Never rebuilds state from Markdown snapshots."""
    P = L.paths(state_path)
    approval = (args.get("user_approval") or "").strip()
    if len(approval) < 5:
        return _fail("APPROVAL_REQUIRED", "recover_state needs the user's explicit approval. Pass user_approval with the user's words (quote them). "
                     "Do not call this tool on your own initiative.")
    if args.get("action", "restore_last_good") != "restore_last_good":
        return _fail("BAD_ACTION", "The only supported action is restore_last_good.")
    if not os.path.exists(P["last_good"]):
        return _fail("NO_LAST_GOOD", "There is no last-known-good state to restore. Do not reconstruct state from snapshots. Report to the user.")
    try:
        with open(P["last_good"], encoding="utf-8") as f:
            good = json.load(f)
    except (OSError, ValueError) as e:
        return _fail("LAST_GOOD_UNREADABLE", "The last-known-good file is unreadable: %s. Report to the user." % e)
    saved = None
    if os.path.exists(P["state"]):
        saved = L.next_corrupt_name(state_path)
        shutil.copy2(P["state"], saved)           # preserve the set-aside state; never delete it
    L.atomic_write_json(P["state"], good)
    ev = L.append(P["event"], {"kind": "recovery", "action": "restore_last_good", "user_approval": approval,
                               "reason": args.get("reason", ""), "state_hash": L.state_hash(good),
                               "discarded_state_saved_as": os.path.basename(saved) if saved else None,
                               "restored_mechanical_events": sum(1 for e in good.get("log", []) if e.get("tool") not in ("session_state", "odds", "note", "mechanics_export", "verify_state", "sealed_inspect", "sealed_disclose"))})
    return {"ok": True, "result": {"recovered": True, "restored_from": "session.last_good.json", "discarded_state_saved_as": os.path.basename(saved) if saved else None,
                                   "ledger_event": ev["seq"], "next": "Run verify_state and mechanics_export. Tell the user what was lost: calls after the last-good state are in the ledger but not in the restored state."}}


def _checkpoint(args: dict, state_path: str, seed: int) -> dict:
    """E7: mechanics_export, then verify_state, in one call (the caller holds the session lock for both). The export
    is one ledger event (tool mechanics_export); the verify is read-only."""
    sub = {k: v for k, v in args.items() if k == "out_root"}
    ex = _call_locked("mechanics_export", sub, state_path, seed)
    if not ex.get("ok"):
        return dict(ex, checkpoint="export failed: snapshots NOT saved; verify_state not run")
    vr = _call_locked("verify_state", sub, state_path, seed)
    if not vr.get("ok"):
        return dict(vr, checkpoint="export saved, but verify_state failed to run")
    v = vr["result"]
    good = bool(v["ok"] and v["snapshots"]["ok"])
    return {"ok": True, "result": {"checkpoint_ok": good, "saved": ex["result"]["saved"], "verified": ex["result"]["verified"],
                                   "mechanical_events": ex["result"]["mechanical_events"], "event_ledger": v["event_ledger"]["count"],
                                   "sealed_ledger": v["sealed_ledger"]["count"], "state_matches_ledger": v["state_matches_ledger"]["reason"],
                                   "export": ex["result"], "verify": v,
                                   "recommendation": "Checkpoint complete: state consistent, snapshots saved and verified." if good else
                                   "STOP mechanical progression and tell the user: " + v["recommendation"]}}


def call(tool: str, args: Optional[dict] = None, state_path: str = DEFAULT_STATE, seed: int = 1) -> dict:
    """Run one tool. Loads, verifies, runs, saves (atomically), and ledgers. Returns {"ok": bool, "result"|"error": ...}.
    The whole call holds the session lock, so two engine processes on the same state file run one call at a time."""
    if tool not in TOOLS:
        return {"ok": False, "error": "Unknown tool '%s'. Tools: %s" % (tool, ", ".join(sorted(TOOLS)))}
    state_dir = os.path.dirname(os.path.abspath(state_path))
    if not os.path.isdir(state_dir) and tool != "session_new":
        return _call_locked(tool, args, state_path, seed)       # no session folder: nothing on disk to protect
    try:
        with L.session_lock(state_path) as lk:
            res = _call_locked(tool, args, state_path, seed)
    except L.LockBusy as e:
        return _fail("STATE_LOCKED", "Another engine process is using this session (%s). Nothing was changed. Retry the call. "
                     "If it keeps happening, check for a second engine (Claude Desktop and Claude Code) or a stuck process." % e)
    if lk.get("broke_stale_lock") and isinstance(res, dict):
        res = dict(res, lock_warning="A stale session lock (older than %ds) was removed before this call: %s"
                   % (L.LOCK_STALE_AFTER, lk["broke_stale_lock"]))
    return res


def _call_locked(tool: str, args: Optional[dict], state_path: str, seed: int) -> dict:
    args = dict(args or {})
    P = L.paths(state_path)
    try:
        if tool == "recover_state":
            return _recover(args, state_path)
        if tool == "scene_checkpoint":
            return _checkpoint(args, state_path, seed)
        if tool == "session_new":
            res = TOOLS[tool](None, _state_path=state_path, **args)
            st = res.pop("_new_state")
            archived = L.archive_previous(state_path)
            L.atomic_write_json(state_path, st)
            L.atomic_write_json(P["last_good"], st)
            ev = L.append(P["event"], {"kind": "session_new", "call": 0, "tool": "session_new", "args": args, "state_hash": L.state_hash(st),
                                       "archived_previous": archived, "seed": res["seed"], "seed_source": res["seed_source"],
                                       "campaign": res["campaign"], "advancements_applied": res["advancements_applied"],
                                       "party_source": (dict(res["party_source"], archived_with=archived)
                                                        if res.get("party_source") else None),
                                       "engine": ENGINE_VERSION})
            res["ledger_event"] = ev["seq"]
            if archived:
                res["archived_previous_session_as"] = archived
            if res.get("party_source"):
                res["party_source"]["archived_with"] = archived   # the sealed entry now lives in memory/gm_only/<archived>/
            return {"ok": True, "result": res}

        fn = TOOLS[tool]
        if not os.path.exists(state_path):
            if tool in STATELESS:
                state, persist = {"seed": seed, "rng_state": None, "rolls": 0, "log": [], "calls": 0}, False
            else:
                return _fail("NO_SESSION", "No session file at %s. Call session_new first." % state_path)
        else:
            try:
                state = load_state(state_path)
            except ValueError as e:
                if tool in READONLY:
                    return _fail("STATE_CORRUPT", "The state file cannot be parsed: %s" % e)
                return _fail("STATE_CORRUPT", "STOP mechanical progression. The state file cannot be parsed: %s. Preserve it. Last known-good: %s. "
                             "Report to the user; with their explicit approval use recover_state. Never rebuild from snapshots." % (e, P["last_good"]))
            persist = True

        cons = L.check_consistency(state, state_path) if persist else {"consistent": True, "adopt": False}
        try:
            tail_at_load = L.tail_hash(P["event"]) if persist else None
        except ValueError:
            tail_at_load = None
        if persist and not cons["consistent"] and tool not in READONLY:
            return _fail("STATE_INCONSISTENT", "STOP mechanical progression. %s. Preserve the files and report to the user. "
                         "With their explicit approval, use recover_state(action='restore_last_good'). Never rebuild state from Markdown snapshots." % cons["reason"])

        rng = _rng(state) if tool in NEEDS_RNG else None
        if rng is not None:
            args["rng"] = rng
        args["_state_path"] = state_path
        res = fn(state, **args)
        if rng is not None:
            state["rng_state"] = rng.state()
            state["rolls"] = state.get("rolls", 0) + 1
        if persist and not cons["consistent"]:
            res = dict(res, integrity_warning="STATE_INCONSISTENT: " + cons["reason"] + " Read-only result; do not progress mechanics.")
        if tool in READONLY:
            return {"ok": True, "result": res}          # read-only: no log entry, no state write, no ledger event
        state["calls"] = state.get("calls", 0) + 1
        logged = _log_args(tool, args)
        state.setdefault("log", []).append({"n": state["calls"], "tool": tool, "args": logged, "result": _redact(res)})
        if persist:
            try:
                now = L.tail_hash(P["event"])
            except ValueError:
                now = "unreadable"
            if now != tail_at_load:
                return _fail("STALE_WRITE", "The event ledger changed while this call ran (another engine process wrote to the session). "
                             "This call's result was NOT saved, so nothing was overwritten. Run verify_state, then retry. "
                             "If this call made a sealed roll, it is recorded in the sealed ledger and must not be rerolled (use sealed_inspect).")
            try:
                prev_ok = cons["consistent"]
                if prev_ok and os.path.exists(state_path):
                    L.copy_atomic(state_path, P["last_good"])               # the verified, pre-call state
                L.atomic_write_json(state_path, state)
            except OSError as e:
                return _fail("STATE_WRITE_FAILED", "The state could not be saved (%s). The previous state is intact. Do not report this action as completed. "
                             "If this call made a sealed roll, it is recorded in the sealed ledger and must not be rerolled (use sealed_inspect)." % e)
            ev = {"kind": "call", "call": state["calls"], "tool": tool, "args": logged, "rolls": _compact_rolls(res),
                  "sealed_refs": _sealed_refs(res), "state_hash": L.state_hash(state)}
            if tool in TESTED_TOOLS:
                ev["tests"] = _ability_tests(tool, res)     # E5: Attribute and Ability for marks_report
            if cons.get("adopt"):
                ev["adopted_existing_state"] = True
            L.append(P["event"], ev)
        return {"ok": True, "result": res}
    except ToolError as e:
        return {"ok": False, "error": str(e)}
    except (KeyError, TypeError, ValueError, OSError) as e:
        return {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}


def player_safe(response: dict) -> dict:
    """Strip GM-only blocks from a tool response before showing it to player agents.
    This is OUTPUT FILTERING, not isolation: a process that can read the files can still read the sealed ledger."""
    def strip(x):
        if isinstance(x, dict):
            if x.get("gm_only"):
                return {"hidden": "GM-only result withheld"}
            return {k: strip(v) for k, v in x.items() if k not in ("scorpion", "gm_only_notice", "sealed_ref", "roll_id", "ledger_hash")}
        if isinstance(x, list):
            return [strip(i) for i in x]
        return x
    return strip(response)
