# Wyrd Star Ruleset Module (WYRD-STAR-NG)

A ruleset module for the roleplay-agent project. It adds the **Wyrd Star Magic System (Era of the New Gods module)**, a deterministic **rules engine**, role cards, and the test campaign **The Quiet Vault**.

It sits **under** the framework: `CORE_RULES.md` (CORE-001) and `ACTIVE_CAMPAIGN.md` govern. Start with `RULESET.md` (the manifest). For installing and playing, see `QUICKSTART.md` at the project root.

**Licence:** all rights reserved; see `LICENSE` in this folder. **Rules version:** Rules Draft v0.25 / Quick Start playtest draft 1. **Engine:** 0.28-playtest, with 41 tools (5 in the player role, 4 in the analyst role). **Tests:** 158 (`python -m unittest discover -s tests`, run from this folder).

```
RULESET.md                     manifest: engine state contract, snapshots, ledgers, sealed rolls
RECOVERY.md                    what to do when engine state is missing, corrupt, or inconsistent
LICENSE                        all rights reserved, with tester permission
rules/RULES.md                 the rules, with citeable IDs (R-ROLL-5, R-AMB-1, ...)
rules/RULINGS.md               the rulings log (RUL-01 to RUL-52; status per entry)
agents/                        role cards: GM (Game Master mode), Player (Ensemble Actor mode)
characters/                    six pregenerated characters (mechanics, JSON) and their voice cards
campaign/primer.md             player-safe setting primer
campaign/quiet_vault_v3.md     GM-ONLY: the scenario (with quiet_vault_v3_npc_voices.md)
campaign/quiet_vault_v2.md     GM-ONLY: reference for v3 (v3 points into it)
campaign/quiet_vault.md, .json GM-ONLY: v1, reference for v3 (foe templates, hooks)
setting/                       setting canon (LORE_CANON.md); GM-ONLY figure voices and agenda tables
engine/wyrdstar/               the rules engine (pure Python 3, standard library only)
tools/mcp_server.py            MCP server: exposes the engine to Claude Code
tools/tool_definitions.json    the tool schemas
tools/smoke_test.py            preflight: uses a temporary session; never touches memory/
tools/run_tool.py              one-call JSON bridge (for scripts)
tools/make_odds_table.py       writes ODDS_TABLE.md (exact odds; --check tests freshness)
tools/make_examples.py         regenerates examples/tool_call_examples.md
tools/archive_manifest.py      hash manifest for archived runs (used by the engine's analyst role)
ODDS_TABLE.md                  generated odds table: pools 1-15 x difficulties 1-5; contest grid 1-12
examples/                      real output from every tool
playtest/                      the meta layer: protocol, issue and session-log templates, scene reports
sim/run_sim.py                 Monte Carlo fight simulator built on the real engine
tests/                         engine, integrity and MCP tests
state/                         default state folder when the engine runs outside a project
```

## Quick use

Use `python` or `py`, whichever runs Python 3.8 or newer on your machine.

**Careful inside the tester pack:** these commands find the project and write to the live game's `memory/mechanical_state/`. To experiment without touching your game, add `--state %TEMP%\wyrd_test.json` to the `wyrd.py` commands.

```
cd rulesets/wyrd_star_new_gods
python wyrd.py call session_new '{"seed":7,"party":["garrick_stone","tobin_vale"]}'
python wyrd.py call attack '{"attacker":"garrick","target":"g","weapon":"sword"}'
python wyrd.py odds 6 3
python -m unittest discover -s tests
python tools/smoke_test.py
python sim/run_sim.py -n 500
```

- **In a project** (a parent folder contains `ACTIVE_CAMPAIGN.md` or `CORE_RULES.md`), state is written to `memory/mechanical_state/session.json`. Standalone, it goes to `state/session.json`. `WYRDSTAR_STATE` overrides both.
- Same seed plus the same calls gives the same dice. Every call is logged.
- A result marked `"gm_only": true` (the Scorpion die) is a **sealed roll**: hidden from characters, never from the user. It is recorded immediately in `sealed_ledger.jsonl`. `WYRDSTAR_ROLE=player` allows only the five player tools and filters their output (it is not file isolation).
- Every mechanical call is saved atomically, ledgered with the hash of the resulting state, and checked on the next call. A tampered or corrupt state stops mechanical progression (`RECOVERY.md`).
- `mechanics_export` regenerates read-only Markdown snapshots and reports `saved: false` if any step fails. `verify_state` checks state vs ledger, both hash chains, and snapshot freshness.

## What the engine does and does not do

It handles dice, odds, outcomes, Snags, AP, attacks, harm and armor, maneuvers and Conditions, spells and workings, reserve (Spent, committing), draws, the Scorpion die, initiative and Momentum, clocks, and foe building. It does **not** model Position, most non-damage spell effects, Rites, the digital layer beyond the mapping in R-DIG-6, patron Favor and Debt, or advancement. `rules/RULES.md` §10 lists what agents handle by hand.
