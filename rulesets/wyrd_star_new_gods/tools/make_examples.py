#!/usr/bin/env python3
"""Regenerate examples/tool_call_examples.md from real engine runs (seed 11)."""
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
from wyrdstar import session as S  # noqa: E402

path = os.path.join(tempfile.mkdtemp(), "s.json")
with open(os.path.join(ROOT, "campaign", "quiet_vault.json"), encoding="utf-8") as _f:
    camp = json.load(_f)
parts = ["# Tool Call Examples\n",
         "Real output from the engine (seed 11). Each block shows the call a GM agent would make and what the engine returns (trimmed where long). Use these as patterns.\n",
         "Regenerate with `python tools/make_examples.py`. Reproduce a single call with `python wyrd.py call <tool> '<json>' --seed 11`.\n"]


def show(title, tool, args, note=None, maxlen=1100):
    r = S.call(tool, args, state_path=path, seed=11)
    txt = json.dumps(r, ensure_ascii=False)
    if len(txt) > maxlen:
        txt = txt[:maxlen] + " ...(trimmed)"
    parts.append("## %s\n" % title)
    if note:
        parts.append(note + "\n")
    parts.append("```\ncall: %s %s\n```\n" % (tool, json.dumps(args, ensure_ascii=False)))
    parts.append("```json\n%s\n```\n" % txt)
    return r


show("1. Start a session", "session_new", {"name": "quiet_vault_run1", "seed": 11,
     "party": ["garrick_stone", "wren_tallow", "kesa_orin", "tobin_vale"],
     "foes": [camp["foes"]["guardian"], camp["foes"]["scavengers"]]}, "Foe specs come straight from `campaign/quiet_vault.json`.")
show("2. Check the state at the start of a turn", "session_state", {},
     "Call this every turn. Track: `-` empty box, `B` Bruise, `W` Wound, `S` Severe.", maxlen=1500)
show("3. The players set the scene goal", "scene_set", {"name": "The gate", "goal": "Get past the guardian without waking the whole ridge."})
show("4. An ordinary check", "check", {"who": "tobin_vale", "attribute": "Mind", "ability": "Sensing", "difficulty": 2, "label": "Tobin surveys the ground"},
     "Tobin has no Sensing, so the pool is Mind 4 + 0. The engine reports the pool breakdown.")
show("5. Odds before calling for a roll", "odds", {"pool": 6, "difficulty": 3})
show("6. A risky free draw (GM-only block inside)", "draw", {"who": "kesa_orin", "size": 2, "circle": 1, "place": "relic"},
     "The `scorpion` block is GM-ONLY. Never show it to players.", maxlen=1800)
last = [e for e in S.load_state(path)["log"] if e["tool"] == "draw"][-1]
safe = S.player_safe({"ok": True, "result": last["result"]})
parts.append("## 7. The same draw, player-safe\n")
parts.append("Run player agents with `WYRDSTAR_ROLE=player` (or pass `--player-safe`). The `scorpion` block is removed:\n")
parts.append("```json\n%s\n```\n" % json.dumps(safe, ensure_ascii=False)[:1000])
show("8. Roll initiative", "initiative", {})
show("9. A weapon attack", "attack", {"attacker": "garrick_stone", "target": "guardian", "weapon": "sword"},
     "AP is spent automatically. The difficulty is the target's Defense, with every modifier listed.", maxlen=1900)
show("10. Aid an ally", "aid", {"helper": "tobin_vale", "ally": "wren_tallow"})
show("11. A maneuver", "maneuver", {"actor": "wren_tallow", "target": "guardian", "attribute": "Body", "ability": "Stealth", "size": "minor", "condition": "Off-balance"}, maxlen=1500)
show("12. Cast a known spell", "cast", {"caster": "tobin_vale", "spell": "Kinetic Ward", "target": "garrick_stone"}, maxlen=1400)
show("13. Create a clock", "clock", {"id": "disable", "op": "create", "size": 4})
show("14. Advance it by outcome", "clock", {"id": "disable", "op": "advance", "outcome": "clean_success", "edges": 1})
show("15. An AP error (a rules limit, not a bug)", "attack", {"attacker": "garrick_stone", "target": "guardian", "weapon": "sword"},
     "Garrick has 5 AP and has spent 3, so a second sword attack costs more than he has left. Tell the player what they can still afford.")
show("16. The guardian's Sentinel free attack", "attack", {"attacker": "guardian", "target": "garrick_stone", "weapon": "slam", "free": True}, maxlen=1500)
for _ in range(2):
    S.call("next_round", {}, state_path=path)
show("17. The round 3 reminder", "next_round", {}, "From round 3 the tool reminds the GM about the three-round guideline.")
show("18. Log a playtest note", "note", {"text": "RUL-25: the guardian has 2 AP and cannot afford a Standard attack; used a Sentinel free attack and a Light swat.", "kind": "issue"})
out = os.path.join(ROOT, "examples", "tool_call_examples.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(parts))
print("wrote", out)
