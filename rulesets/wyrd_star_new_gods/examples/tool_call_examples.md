# Tool Call Examples

Real output from the engine (seed 11). Each block shows the call a GM agent would make and what the engine returns (trimmed where long). Use these as patterns.

Regenerate with `python tools/make_examples.py`. Reproduce a single call with `python wyrd.py call <tool> '<json>' --seed 11`.

## 1. Start a session

Foe specs come straight from `campaign/quiet_vault.json`.

```
call: session_new {"name": "quiet_vault_run1", "seed": 11, "party": ["garrick_stone", "wren_tallow", "kesa_orin", "tobin_vale"], "foes": [{"id": "guardian", "name": "Damaged guardian automaton", "template": "T1 veteran", "type": "Construct", "zone": "The gate", "abilities": ["Sentinel: free attack on anyone entering or leaving its zone"], "weapons": [{"name": "slam", "base": 2, "kind": "Wound", "size": "Standard", "ability": "attack", "notes": "Standard (3 AP): only usable by Sentinel as a free attack, because the guardian has 2 AP", "range": "Close", "piercing": 0, "tags": []}, {"name": "swat", "base": 1, "kind": "Wound", "size": "Light", "ability": "attack", "notes": "Light (2 AP): its normal action on its own turn", "range": "Close", "piercing": 0, "tags": []}]}, {"id": "scavengers", "name": "Scavenger crew", "template": "T1 mook", "roles": ["Thug"], "group": true, "zone": "Ridge approach", "abilities": ["Acts as one unit. Desperate villagers."]}]}
```

```json
{"ok": true, "result": {"created": "quiet_vault_run1", "seed": 11, "party": ["garrick_stone", "wren_tallow", "kesa_orin", "tobin_vale"], "foes": ["guardian", "scavengers"], "ledger_event": 1}}
```

## 2. Check the state at the start of a turn

Call this every turn. Track: `-` empty box, `B` Bruise, `W` Wound, `S` Severe.

```
call: session_state {}
```

```json
{"ok": true, "result": {"name": "quiet_vault_run1", "round": 0, "scene": {"goal": null, "name": null}, "order": [], "combatants": [{"id": "garrick_stone", "name": "Garrick Stone", "side": "party", "zone": "Close", "track": "---------", "unmarked": 9, "wound_penalty": 0, "out": false, "dying": false, "defense": 2, "ap": "5/5", "reserve": "2/2 (committed 0)", "willpower": "4/4", "conditions": [], "bonus_dice": 0}, {"id": "wren_tallow", "name": "Wren Tallow", "side": "party", "zone": "Close", "track": "--------", "unmarked": 8, "wound_penalty": 0, "out": false, "dying": false, "defense": 2, "ap": "4/4", "reserve": "2/2 (committed 0)", "willpower": "3/3", "conditions": [], "bonus_dice": 0}, {"id": "kesa_orin", "name": "Kesa Orin", "side": "party", "zone": "Close", "track": "--------", "unmarked": 8, "wound_penalty": 0, "out": false, "dying": false, "defense": 1, "ap": "4/4", "reserve": "6/6 (committed 0)", "willpower": "5/5", "conditions": [], "bonus_dice": 0}, {"id": "tobin_vale", "name": "Tobin Vale", "side": "party", "zone": "Close", "track": "-------", "unmarked": 7, "wound_penalty": 0, "out": false, "dying": false, "defense": 1, "ap": "5/5", "reserve": "4/4 (committed 0)", "willpower": "3/3", "conditions": [], "bonus_dice": 0}, {"id": "guardian", "name": "Damaged guardian automaton", "side": "foe", "zone": "The gate", "track": "----------", "unmarked": 10, "wound_penalty": 0, "out": false, "dying": false, "defense": 3, "ap": "2/2", "reserve": "0", "willpower": "-", "conditio ...(trimmed)
```

## 3. The players set the scene goal

```
call: scene_set {"name": "The gate", "goal": "Get past the guardian without waking the whole ridge."}
```

```json
{"ok": true, "result": {"scene": {"goal": "Get past the guardian without waking the whole ridge.", "name": "The gate"}, "note": "Players set the scene goal. The GM has the final say on changing or ending the scene."}}
```

## 4. An ordinary check

Tobin has no Sensing, so the pool is Mind 4 + 0. The engine reports the pool breakdown.

```
call: check {"who": "tobin_vale", "attribute": "Mind", "ability": "Sensing", "difficulty": 2, "label": "Tobin surveys the ground"}
```

```json
{"ok": true, "result": {"pool": 4, "chance_die": false, "dice": [8, 9, 8, 8], "successes": 4, "tens": 0, "bonus": 0, "ones": 0, "snag": false, "label": "Tobin surveys the ground", "difficulty": 2, "difficulty_name": "Standard", "margin": 2, "outcome": "clean_success", "edges": 2, "succeeded": true, "snag_effect": null, "who": "Tobin Vale", "pool_breakdown": {"base": 4, "extra": 0, "bonus_dice": 0, "penalty": 0, "total": 4}}}
```

## 5. Odds before calling for a roll

```
call: odds {"pool": 6, "difficulty": 3}
```

```json
{"ok": true, "result": {"pool": 6, "difficulty": 3, "p_success": 0.2917, "outcomes": {"clean_success": 0.1185, "success_with_complication": 0.1732, "near_miss": 0.2881, "failure_with_consequence": 0.4202}, "p_snag": 0.1199}}
```

## 6. A risky free draw (GM-only block inside)

The `scorpion` block is GM-ONLY. Never show it to players.

```
call: draw {"who": "kesa_orin", "size": 2, "circle": 1, "place": "relic"}
```

```json
{"ok": true, "result": {"who": "Kesa Orin", "size": 2, "draw_attribute": "Body", "pool_breakdown": {"base": 5, "extra": 0, "bonus_dice": 0, "penalty": 0, "total": 5}, "roll": {"pool": 5, "chance_die": false, "dice": [9, 10, 4, 3, 9], "successes": 3, "tens": 1, "bonus": 0, "ones": 0, "snag": false, "label": "Kesa Orin draws (size 2)", "difficulty": 2, "difficulty_name": "Standard", "margin": 1, "outcome": "clean_success", "edges": 1, "succeeded": true, "snag_effect": null}, "points_drawn": 4, "drawn_points_total": 4, "scorpion": {"gm_only": true, "circle": 1, "place": "relic", "roll": 8, "threshold": 1, "triggered": false, "tier": null, "effect": null, "narration_hint": "No scorpion. Say nothing: the absence of trouble should look ordinary.", "sealed_ref": 1, "roll_id": "auto-3", "ledger_hash": "24fb7e4e29e8ab2f"}, "gm_only_notice": "The 'scorpion' block is GM-only: hidden from characters, never from the user. It is already recorded in the sealed ledger."}}
```

## 7. The same draw, player-safe

Player-safe filtering (`--player-safe`, or any call in the `WYRDSTAR_ROLE=player` role) removes the `scorpion` block. Since CHG-064 a player-role agent cannot call `draw` itself; the GM makes the roll. This is what the same result looks like after filtering:

```json
{"ok": true, "result": {"who": "Kesa Orin", "size": 2, "draw_attribute": "Body", "pool_breakdown": {"base": 5, "extra": 0, "bonus_dice": 0, "penalty": 0, "total": 5}, "roll": {"pool": 5, "chance_die": false, "dice": [9, 10, 4, 3, 9], "successes": 3, "tens": 1, "bonus": 0, "ones": 0, "snag": false, "label": "Kesa Orin draws (size 2)", "difficulty": 2, "difficulty_name": "Standard", "margin": 1, "outcome": "clean_success", "edges": 1, "succeeded": true, "snag_effect": null}, "points_drawn": 4, "drawn_points_total": 4}}
```

## 8. Roll initiative

```
call: initiative {}
```

```json
{"ok": true, "result": {"order": ["tobin_vale", "garrick_stone", "kesa_orin", "scavengers", "wren_tallow", "guardian"], "details": {"tobin_vale": {"successes": 4, "pool": 5, "dice": [10, 3, 10, 1, 9]}, "garrick_stone": {"successes": 2, "pool": 4, "dice": [10, 3, 2, 8]}, "kesa_orin": {"successes": 2, "pool": 3, "dice": [10, 7, 8]}, "scavengers": {"successes": 2, "pool": 4, "dice": [4, 10, 1, 8]}, "wren_tallow": {"successes": 1, "pool": 5, "dice": [5, 3, 2, 9, 1]}, "guardian": {"successes": 0, "pool": 4, "dice": [2, 1, 1, 4]}}, "order_names": ["Tobin Vale", "Garrick Stone", "Kesa Orin", "Scavenger crew", "Wren Tallow", "Damaged guardian automaton"]}}
```

## 9. A weapon attack

AP is spent automatically. The difficulty is the target's Defense, with every modifier listed.

```
call: attack {"attacker": "garrick_stone", "target": "guardian", "weapon": "sword"}
```

```json
{"ok": true, "result": {"attacker": "Garrick Stone", "target": "Damaged guardian automaton", "weapon": "sword", "ap_spent": 3, "pool_breakdown": {"base": 7, "extra": 0, "bonus_dice": 0, "penalty": 0, "total": 7}, "difficulty_breakdown": {"difficulty": 3, "parts": {"defense": 3}}, "roll": {"pool": 7, "chance_die": false, "dice": [6, 8, 10, 4, 9, 4, 5], "successes": 3, "tens": 1, "bonus": 0, "ones": 0, "snag": false, "label": "Garrick Stone attacks Damaged guardian automaton with sword", "difficulty": 3, "difficulty_name": "Hard", "margin": 0, "outcome": "success_with_complication", "edges": 0, "succeeded": true, "snag_effect": null}, "harm": {"target": "Damaged guardian automaton", "kind": "Wound", "boxes": 2, "armor_applied": 0, "marked": {"B": 0, "W": 2, "S": 0}, "notes": ["marked", "marked"], "track": "WW--------", "unmarked": 8, "penalty": 0, "out": false, "dying": false}, "edges_available": 0, "target_status": {"id": "guardian", "name": "Damaged guardian automaton", "side": "foe", "zone": "The gate", "track": "WW--------", "unmarked": 8, "wound_penalty": 0, "out": false, "dying": false, "defense": 3, "ap": "2/2", "reserve": "0", "willpower": "-", "conditions": [], "bonus_dice": 0}}}
```

## 10. Aid an ally

```
call: aid {"helper": "tobin_vale", "ally": "wren_tallow"}
```

```json
{"ok": true, "result": {"helper": "Tobin Vale", "ally": "Wren Tallow", "ally_bonus_dice": 1}}
```

## 11. A maneuver

```
call: maneuver {"actor": "wren_tallow", "target": "guardian", "attribute": "Body", "ability": "Stealth", "size": "minor", "condition": "Off-balance"}
```

```json
{"ok": true, "result": {"actor": "Wren Tallow", "target": "Damaged guardian automaton", "ap_spent": 2, "pool_breakdown": {"base": 5, "extra": 0, "bonus_dice": 1, "penalty": 0, "total": 6}, "difficulty_breakdown": {"difficulty": 4, "parts": {"defense": 3, "multiple_attacks": 1}}, "roll": {"pool": 6, "chance_die": false, "dice": [8, 1, 2, 8, 5, 7], "successes": 2, "tens": 0, "bonus": 0, "ones": 1, "snag": false, "label": "Wren Tallow maneuvers against Damaged guardian automaton", "difficulty": 4, "difficulty_name": "Extreme", "margin": -2, "outcome": "failure_with_consequence", "edges": 0, "succeeded": false, "snag_effect": null}}}
```

## 12. Cast a known spell

```
call: cast {"caster": "tobin_vale", "spell": "Kinetic Ward", "target": "garrick_stone"}
```

```json
{"ok": true, "result": {"caster": "Tobin Vale", "spell": "Kinetic Ward", "level": 2, "kind": "spell", "reserve_spent": 2, "drawn_points_used": 0, "ap_spent": 2, "reserve_left": 2, "went_spent": false, "pool_breakdown": {"base": 7, "extra": 0, "bonus_dice": 0, "penalty": 0, "total": 7}, "difficulty_breakdown": {"difficulty": 1, "parts": {}}, "roll": {"pool": 7, "chance_die": false, "dice": [9, 2, 5, 6, 4, 9, 5], "successes": 2, "tens": 0, "bonus": 0, "ones": 0, "snag": false, "label": "Tobin Vale casts Kinetic Ward", "difficulty": 1, "difficulty_name": "Routine", "margin": 1, "outcome": "clean_success", "edges": 1, "succeeded": true, "snag_effect": null}, "effect_if_successful": "One ally in your zone gains +1 Defense until end of scene or until broken (Hard test, or 3 harm)."}}
```

## 13. Create a clock

```
call: clock {"id": "disable", "op": "create", "size": 4}
```

```json
{"ok": true, "result": {"created": "disable", "size": 4}}
```

## 14. Advance it by outcome

```
call: clock {"id": "disable", "op": "advance", "outcome": "clean_success", "edges": 1}
```

```json
{"ok": true, "result": {"id": "disable", "filled": 2, "size": 4, "full": false, "added": 2, "side_effect": null}}
```

## 15. An AP error (a rules limit, not a bug)

Garrick has 5 AP and has spent 3, so a second sword attack costs more than he has left. Tell the player what they can still afford.

```
call: attack {"attacker": "garrick_stone", "target": "guardian", "weapon": "sword"}
```

```json
{"ok": false, "error": "Garrick Stone has 2 AP left and this action costs 3."}
```

## 16. The guardian's Sentinel free attack

```
call: attack {"attacker": "guardian", "target": "garrick_stone", "weapon": "slam", "free": true}
```

```json
{"ok": true, "result": {"attacker": "Damaged guardian automaton", "target": "Garrick Stone", "weapon": "slam", "ap_spent": 0, "pool_breakdown": {"base": 4, "extra": 0, "bonus_dice": 0, "penalty": 0, "total": 4}, "difficulty_breakdown": {"difficulty": 3, "parts": {"defense": 2, "shield": 1}}, "roll": {"pool": 4, "chance_die": false, "dice": [1, 2, 10, 2], "successes": 1, "tens": 1, "bonus": 0, "ones": 1, "snag": false, "label": "Damaged guardian automaton attacks Garrick Stone with slam", "difficulty": 3, "difficulty_name": "Hard", "margin": -2, "outcome": "failure_with_consequence", "edges": 0, "succeeded": false, "snag_effect": null}, "consequence": "Miss. The opponent gains Position, an opening, or a hit on the attacker.", "target_status": {"id": "garrick_stone", "name": "Garrick Stone", "side": "party", "zone": "Close", "track": "---------", "unmarked": 9, "wound_penalty": 0, "out": false, "dying": false, "defense": 2, "ap": "2/5", "reserve": "2/2 (committed 0)", "willpower": "4/4", "conditions": [], "bonus_dice": 0}}}
```

## 17. The round 3 reminder

From round 3 the tool reminds the GM about the three-round guideline.

```
call: next_round {}
```

```json
{"ok": true, "result": {"round": 3, "reminder": "Round 3. Exchanges should last three rounds or fewer. Ask whether the scene still serves its purpose. At round 3, wrap up with diceless actions or one high-risk roll.", "ap": {"garrick_stone": 5, "wren_tallow": 4, "kesa_orin": 4, "tobin_vale": 5, "guardian": 2, "scavengers": 3}}}
```

## 18. Log a playtest note

```
call: note {"text": "RUL-25: the guardian has 2 AP and cannot afford a Standard attack; used a Sentinel free attack and a Light swat.", "kind": "issue"}
```

```json
{"ok": true, "result": {"logged": "issue", "count": 1}}
```
