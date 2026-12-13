# Ruleset Manifest: WYRD-STAR-NG

This folder is a **ruleset module** for the roleplay-agent project (`ACTIVE_CAMPAIGN.md` §4). It plugs into the existing framework and does not replace `CORE_RULES.md`, `ACTIVE_CAMPAIGN.md`, or the memory protocol.

| Field | Value |
|---|---|
| Ruleset ID | `WYRD-STAR-NG` |
| Name | Wyrd Star Magic System, Era of the New Gods module |
| Version | Rules Draft v0.25 (Quick Start playtest draft 1); engine `0.28-playtest` |
| Ruleset file | `rules/RULES.md` |
| Rules references | `rules/RULINGS.md` (**proposals** until the user approves each row), `engine/wyrdstar/data/rules_tables.json` |
| Character creation | `rules/RULES.md` §2; six pregenerated characters in `characters/*.json` |
| Campaign module | `campaign/` (`primer.md` player-safe; GM-only: `quiet_vault_v3.md` and `quiet_vault_v3_npc_voices.md`, the scenario; `quiet_vault_v2.md`, `quiet_vault.md` and `quiet_vault.json`, earlier versions that v3 points into, kept as reference) |
| Role cards | `agents/GM_AGENT.md` (Game Master mode), `agents/PLAYER_AGENT.md` (Ensemble Actor mode) |
| Randomness source | the engine (`tools/mcp_server.py`, or `python wyrd.py`): seeded, logged |
| **Canonical playtest location** | `rulesets/wyrd_star_new_gods/playtest/` (the only authoritative playtest log; do not keep duplicates elsewhere) |

## Mechanical procedures (for `ACTIVE_CAMPAIGN.md` §4)

| Procedure | Where |
|---|---|
| Resolution | `rules/RULES.md` §1 (R-ROLL-1 to R-ROLL-12) |
| Difficulty and target numbers | R-ROLL-4, R-ROLL-5; GM guidance in `agents/GM_AGENT.md` §6 |
| Contested actions | R-ATK-1 (attack vs Defense), R-MAN-1 (maneuvers), R-AMB-1 and R-AMB-2 (ambushes) |
| Damage and conditions | R-HARM-1 to R-HARM-5, R-MAN-2 |
| Resource expenditure | R-AE-1 to R-AE-10 (reserve, Spent, committing, draws), R-ROLL-11 (Willpower), R-PAT (patrons) |
| Advancement | R-REW-1 to R-REW-3 |
| Death and incapacitation | R-HARM-4 |
| Other | R-SCORP (the Scorpion die, a sealed roll), R-DIG (digital layer), R-SCENE (scenes, three rounds, clocks) |

## Engine state contract

### Authoritative state

| Item | Value |
|---|---|
| Authoritative file | `memory/mechanical_state/session.json` (`WYRDSTAR_STATE` overrides the path) |
| **Fields the engine owns** | Per combatant: Health track (each box's harm kind), AP left, reserve, committed reserve, drawn points, Willpower, Conditions, banked bonus dice, brace, zone, initiative; plus: scene name and goal, round, initiative order, clocks, Attention, the RNG state and seed, and the engine call log and notes |
| **Fields the engine does NOT own** | Boons, Standing, Scars, Favor and Debt (narrative records), Beliefs, Relationships, knowledge, and every fictional fact. Those live in `memory/` (the engine holds `favor` and `debt` fields, but no tool changes them) |
| Authority rule | For the fields above, the engine file wins. Markdown snapshots are generated, read-only projections. No agent edits a snapshot or treats it as a second source of truth |

### Permitted engine write locations

The engine writes **only** under:

- `memory/mechanical_state/`: `session.json`, `session.last_good.json`, `session.corrupt.N.json`, `event_ledger.jsonl`, `previous_N/`, and the generated snapshots
- `memory/gm_only/`: `sealed_ledger.jsonl`, the generated `SEALED_ROLLS.md` and `FOES_STATE.md`, and `previous_N/`

Without a project root (standalone), the same layout is created next to `state/`.

### Generated snapshots

| File | Visibility |
|---|---|
| `memory/mechanical_state/CHARACTER_MECHANICS.md` | shared |
| `memory/mechanical_state/PARTY_RESOURCES.md` | shared |
| `memory/mechanical_state/EFFECTS_AND_CONDITIONS.md` | shared |
| `memory/mechanical_state/WORLD_MECHANICS.md` | shared |
| `memory/mechanical_state/ROLL_LEDGER.md` | shared (public rolls; sealed rolls are noted only) |
| `memory/gm_only/FOES_STATE.md` | GM-facing |
| `memory/gm_only/SEALED_ROLLS.md` | GM-facing, **user-readable at any time**; regenerated at the moment of each sealed roll |

### Export and verification commands

| Action | Tool call | CLI equivalent (from this folder) |
|---|---|---|
| Regenerate all snapshots, write atomically, read back, verify | `mechanics_export` | `python wyrd.py call mechanics_export` |
| Integrity report (state vs ledger, both hash chains, last-good backup, snapshot freshness) | `verify_state` | `python wyrd.py call verify_state` |
| Read sealed results | `sealed_inspect` (GM) | `python wyrd.py call sealed_inspect` |

`mechanics_export` returns `ok: false` and `saved: false` if any write or verification step fails. **A failed export is not a saved update**; report it.

### Ledgers (audit and recovery)

| Ledger | Path | Contents |
|---|---|---|
| Event ledger | `memory/mechanical_state/event_ledger.jsonl` | One hash-chained event per mechanical call: tool, arguments, the dice rolled, and the **hash of the state file after the call** |
| Sealed ledger | `memory/gm_only/sealed_ledger.jsonl` | Hash-chained sealed rolls (Scorpion die) and their character-facing disclosures. Append-only |
| Last-known-good | `memory/mechanical_state/session.last_good.json` | The last state verified consistent with the event ledger |

These are **tamper-evident, not tamper-proof**. See `RECOVERY.md` for corruption and recovery, and `agents/GM_AGENT.md` §4 for sealed rolls.

## Sealed rolls

A sealed roll (the Scorpion die) is **hidden from characters, not from the user**. The engine generates it once, records it immediately in the sealed ledger and the user-readable `SEALED_ROLLS.md`, and never alters or rerolls it (a repeated `roll_id` is refused). The GM withholds the result from characters until the ruleset's reveal point (scene end, or when the fiction discloses it); `sealed_disclose` records that character-facing disclosure separately. The user may inspect any sealed result at any time. This does not authorize withholding any other mechanical information from the user.

## Ambiguity policy

Order: the rule in `RULES.md` -> an **approved** ruling in `RULINGS.md` (an authorized fallback) -> ask the user if material -> a reversible, labeled assumption. A ruling is authorized only after the user explicitly approves it and the approval is recorded. See `agents/GM_AGENT.md` §5.

## Randomness

Source: the engine. Fallback if it is unavailable: **ask the user to roll physical dice** (d10s) and report the result, or pause. An agent must never simulate or "pick" a roll (CORE §8.4). Verify the engine at initialization with `verify_state` and a read-only call.

## Access boundaries (be honest about them)

- In a **single Claude Desktop session** with access to the whole project, `memory/gm_only/` is an **organizational label, not a security boundary**. The agent observes the role and knowledge rules (CORE §7). Do not describe this as technical isolation.
- `WYRDSTAR_ROLE=player` allows only the five player tools (`session_state`, `odds`, `note`, `verify_state`, `marks_report`), refuses every other tool, and filters what the engine returns. It does not stop a process from reading files.
- `WYRDSTAR_ROLE=analyst` (a developer role, not configured in the tester pack) reads archived runs under `WYRDSTAR_ARCHIVE_ROOT` only, with four read-only tools and no lock; it can't change any state.
- Real isolation needs separate sessions or processes with scoped file and tool permissions, and it should be **tested** before anyone claims it. This pack does not set that up: in the tester pack one session is the GM and holds everything.
