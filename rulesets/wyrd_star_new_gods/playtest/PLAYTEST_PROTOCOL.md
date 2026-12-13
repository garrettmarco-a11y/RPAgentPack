# Playtest Protocol (meta layer)

The campaign is a fiction. The playtest is an experiment about the rules. Keep them apart.

## Two layers

| Layer | Holds | Lives in | Who reads it |
|---|---|---|---|
| **Fiction** | What happened in the story, who knows what, relationships, threads | `memory/` (per the memory protocol) | Everyone at the table |
| **Meta** | Rules friction, balance observations, tooling problems, scene reports, issue reports | `playtest/` | The GM, the analyst, and the user |

**Never put meta content in fiction memory**, and never put story facts only in `playtest/`. A rules complaint is not a story event. A story event is not evidence about balance unless the numbers are recorded.

## What goes where

| Item | Home |
|---|---|
| Scene report | `playtest/sessions/YYYY-MM-DD_<scene>.md` (template: `SESSION_LOG_TEMPLATE.md`) |
| Rules issue | `playtest/issues.md` (template: `ISSUE_TEMPLATE.md`) |
| A new ruling (`RULING-NEW:`) | Engine `note` (kind `issue`), then proposed in `rules/RULINGS.md` for the user to approve |
| Approved rules or configuration changes | `memory/CHANGE_LEDGER.md` (CORE §15 and the memory protocol), plus `rules/RULINGS.md` |
| Roll records | `memory/mechanical_state/ROLL_LEDGER.md` (public), `memory/gm_only/SEALED_ROLLS.md` (sealed), and the engine session file |
| Sealed rolls (the Scorpion die) | Rolled by the engine and recorded at once in `memory/gm_only/sealed_ledger.jsonl` and `SEALED_ROLLS.md`. Hidden from characters, **never from the user**. Character-facing disclosure tracked with `sealed_disclose` |

## Per-scene routine

1. **Before:** note which rules the scene is likely to exercise.
2. **During:** the GM logs `note`s (kinds `issue`, `balance`, `fun`).
3. **After:** the GM runs `mechanics_export`, reads the files back, reveals sealed rolls, and writes the scene report. Players post short player notes.
4. **Periodically:** the analyst audits the session file and the reports, and files issues.

## Rulings and the user

- A ruling the user has approved is an authorized fallback and is applied without asking.
- A proposed ruling is applied only as a reversible, labeled assumption when stakes are low, and the agent asks when stakes are material.
- A change to the **rules** (`RULES.md`, the Rules Draft) needs explicit user approval and a `CHANGE_LEDGER.md` entry.
