# ACTIVE CAMPAIGN — CONFIGURATION (Tester pack: Quiet Vault v3)

**Document ID:** CAMPAIGN-CONFIG-TESTER-001  
**Template Version:** 1.0  
**Configuration Status:** Approved by the pack author for tester games.  
**Campaign Status:** Not Started

> This document configures one campaign series. It does not replace or override CORE_RULES.md.
>
> **The setup.** The tester (the "user" in CORE_RULES.md) plays **one PC**. The agent is the **GM**: it runs the world, every NPC and foe, and the other three PCs of the party. Scenario: **Quiet Vault v3**, two sessions.

## 1. Campaign Identity

- Campaign ID: `WYRD-QV3-TESTER` (engine campaign id: `quiet_vault_v3`)
- Campaign Name: The Quiet Vault
- Setting / Genre: Wyrd Star, Era of the New Gods. Science-fantasy: magic is the visible face of a decaying, largely technological system. Wonder with dread.
- Campaign Premise: Tremors have cracked open the Hollow Ridge, revealing a ruin built before the Ancillians fell. The party is sent to survey it before anyone else claims it.
- Continuity Start Point: the Hollow Ridge approach (v3 Scene 1).
- Campaign Status: Not Started

### Primary References

- Setting: `rulesets/wyrd_star_new_gods/campaign/primer.md` (player-safe); setting canon `rulesets/wyrd_star_new_gods/setting/LORE_CANON.md`
- Scenario (**GM-only**): `rulesets/wyrd_star_new_gods/campaign/quiet_vault_v3.md` and `quiet_vault_v3_npc_voices.md`. v3 builds on `quiet_vault_v2.md` and `quiet_vault.md` (v1) and points into them for some sections; read those sections when v3 sends you there. They are reference, not separate scenarios.
- Style and agent players (**GM-only** where marked): `GM_STYLE.md`; `PLAYER_PERSONAS.md` (GM-only); `rulesets/wyrd_star_new_gods/setting/AGENDA_TABLES.md` (GM-only); `rulesets/wyrd_star_new_gods/characters/VOICES.md`
- Campaign history: none. This is a fresh game.

## 2. Operating Mode

**Default Mode:** Hybrid. One Claude Code session is the Game Master and also portrays the three agent PCs (Ensemble Actor mode, `rulesets/wyrd_star_new_gods/agents/PLAYER_AGENT.md`).

- **Game Master:** runs the world, NPCs and foes; applies the ruleset through the `wyrdstar` engine; makes every roll; makes the init sealed choices. Role card: `rulesets/wyrd_star_new_gods/agents/GM_AGENT.md`.
- **Agent PCs:** each is played through a hidden player persona and pursues a secret agenda per session (`GM_STYLE.md`, Secret agendas and personas). Each acts only on what that character knows.
- **Separation is organizational.** The same session holds all GM-only material. It keeps characters' knowledge apart by role discipline (`memory/gm_only/README.md`).

## 3. Character-Control Roster

| Character ID | Name | Controller | Permissions / Exceptions |
|---|---|---|---|
| The tester's choice of the six pregens | — | **User** | Everything in §3.1 is reserved to the user |
| Three of the remaining five | — | Agent (GM, Ensemble Actor) | Persona and agenda assigned at init by sealed choice |
| The other two | — | Not in play | — |
| `npc-*` | NPCs and foes (`memory/gm_only/NPC_ROSTER.md`, `NPC_VOICES.md`) | GM | — |

Pregens: `tobin_vale`, `kesa_orin`, `brother_halloran`, `mirelle_dask`, `garrick_stone`, `wren_tallow` (sheets in `rulesets/wyrd_star_new_gods/characters/`, profiles in `memory/characters/`). Record the roster in `memory/CHARACTERS.md` at init.

### 3.1 Shared-Control Rules

- **Reserved to the user:** their PC's voluntary actions, dialogue, decisions, feelings and private thoughts; whether to roll at all; whether to spend AP, reserve, Willpower, Boons or a Belief call; counter-proposing a near-miss cost before the roll (RUL-27 as amended).
- **The GM never voices the user's PC.** No lines, promises, feelings or undeclared actions for it, scene-close montages included. If the story needs something from the PC, stop and ask the user.
- **Before every roll for the user's PC,** the GM pauses and states the stakes, the near-miss price, the chance as a band word (`GM_STYLE.md` band table), the boosts that apply, and the Willpower option, then waits for the user to decide whether and how to roll. Pool, dice and percentages go to the user whenever they ask, for that roll.
- **Delegated to the GM:** the agent PCs' choices (through their personas and agendas); NPCs and foes; difficulty and complications; accepting or vetoing near-miss costs; the init sealed choices; scene framing.

## 4. Ruleset Configuration

- Ruleset ID: `WYRD-STAR-NG`
- Ruleset Name: Wyrd Star Magic System, Era of the New Gods module
- Ruleset Version: `0.28-playtest` engine (Rules Draft v0.25)
- Ruleset File: `rulesets/wyrd_star_new_gods/rules/RULES.md`
- Rules Reference: `rulesets/wyrd_star_new_gods/RULESET.md`, `rules/RULINGS.md`, `engine/wyrdstar/data/rules_tables.json`, `ODDS_TABLE.md`
- Character Creation Reference: the six pregens, fresh for each game
- Optional Modules: Attention track (ON); negative Relationships (ON); Oaths (OFF)
- Approved House Rules: NONE. RUL-01 to RUL-52, with the RUL-27 amendment, are approved fallbacks for this playtest.

### Mechanical Procedures

- Resolution: `RULES.md` §1 with RUL-27 as amended (0 successes is a Failure at any difficulty; the GM names the near-miss price before the roll, the player may counter-propose, the GM accepts or vetoes). Once the dice are rolled, the cost can't change (RUL-42).
- Exchanges: `initiative` to begin, `end_exchange` or `scene_set` to end; no AP outside an exchange.
- Contests: `contest`; ties to the defender.
- Beliefs: `belief_call`, +1 die, once per Belief per play session (RUL-50). An unused banked Belief die lapses at the end of the play session (RUL-51).
- Session 2 init: `session_break` (label "Session 2 init") before rolling the Session 2 agendas (v3 §0).
- Foes mid-session: `add_combatant`. Advancement: `advance`; `marks_report` at session close.
- Scene end: `scene_checkpoint` (export and verify in one call).

### Randomness and Transparency

- Randomness source: the **engine** only (the `wyrdstar` MCP server). Unseeded `session_new` draws its seed from the OS; record it.
- Randomness fallback: if the engine is unavailable, stop and tell the user (see `TROUBLESHOOTING.md`). The agent never simulates, estimates or chooses a roll. The user may choose to roll physical d10s instead.
- Roll visibility: as `GM_STYLE.md` sets it. Mechanics stay out of narration; roll offers give the chance as a band word; pools, dice and percentages go to the user on request. Every roll is in the engine's roll ledger.
- Sealed rolls: the Scorpion die and every init `sealed_choice` (party, variants, personas, agendas). Recorded once in `memory/gm_only/`; never rerolled under the same roll_id; reported only as "sealed roll <roll_id> exists, verified: yes/no".

The agent must not invent a roll or silently substitute an outcome.

### Rules Ambiguity

- Reference priority: (1) `RULES.md`; (2) approved rulings in `RULINGS.md`; (3) a temporary ruling.
- **Temporary rulings:** the user is a tester, not the rules designer. When a material gap appears, the GM tells the user the ruling it is making and why, applies it, and logs it as `RULING-NEW` flagged **REVIEW** in the scene report, so it reaches the designer through `FEEDBACK.md`.

## 5. Narrative Configuration

- Tone: Wonder with dread. The ruin offers power, and the price is hidden in the details.

### Style (GM_STYLE.md, setup choices)

At init the GM asks the user for the six setup choices in `GM_STYLE.md`, offering the defaults, and records the answers here.

| Choice | This game |
| --- | --- |
| Voice preset | `[ASK AT INIT]` |
| Person and tense | `[ASK AT INIT]` |
| Humor | `[ASK AT INIT]` |
| Agent PC presence | `[ASK AT INIT]` |
| Content intensity | `[ASK AT INIT]` |
| Difficult players | `[ASK AT INIT]` (default Off) |

- Everything else in `GM_STYLE.md` applies as written: distinct voices for every NPC, no repeated recaps, short option lists, and rulings that do not simply give the players what they want.
- Voice cards: campaign NPCs in `memory/gm_only/NPC_VOICES.md` (copied from `quiet_vault_v3_npc_voices.md` at init); PCs in their profiles (from `characters/VOICES.md`); recurring setting figures in `setting/FIGURE_VOICES.md` (GM-only).
- **Spoiler discipline:** narration, recaps and reports never reveal variant choices, secrets, sealed results, the agent PCs' agendas or personas, except through what the user's character perceives.

### Scene Conventions

- Scenes begin with the GM's framing; the user and the agent PCs set the scene goal.
- Scenes end when the goal is met or fails. The GM runs `scene_checkpoint`, adds a 3-5 line stub to `memory/SESSION_LOG.md`, and writes a short scene report in `rulesets/wyrd_star_new_gods/playtest/sessions/` (rules observations only, no GM-only content).

## 6. Autonomy and Decision Authority

- **Delegated to the GM:** NPC and foe behaviour; the agent PCs; difficulty and complications; Attention and clocks; init sealed choices; agenda approval and rerolls; delivery of Scorpion results; scene reports and playtest notes; temporary rulings (§4).
- **Reserved to the user:** everything in §3.1; the Style choices; ending or pausing the game; changing this configuration.
- **Restrictions:**
  - **Never write GM-only content to Claude Code's own memory** (`MEMORY.md` or any auto-memory file). Keep it in `memory/gm_only/`.
  - Keep GM-only content out of shared memory files, out of chat, and out of scene reports.
  - Do not rescue characters for dramatic convenience.
  - Never edit controlled documents: `CORE_RULES.md`, `MEMORY_PROTOCOL.md`, this file (except the Style table and §10 at init), `RULES.md`, `RULINGS.md`, the scenario files or setting canon.

## 7. Memory Locations

- Campaign memory: `memory/` (`CAMPAIGN_STATE.md`, `CHARACTERS.md`, `characters/`, `RELATIONSHIPS.md`, `SESSION_LOG.md`, `OPEN_THREADS.md`, `WORLD_LORE.md`)
- Mechanical state: `memory/mechanical_state/` (`session.json` authoritative; created by `session_new`)
- GM-only memory: `memory/gm_only/` (`TRUTHS.md`, `NPC_ROSTER.md`, `NPC_VOICES.md`, `PERSONAS.md`, `AGENDAS.md`, created by the GM at init; `SEALED_ROLLS.md` and the sealed ledger, created by the engine)
- Memory change ledger: `memory/CHANGE_LEDGER.md`
- Playtest layer (rules observations, not fiction): `rulesets/wyrd_star_new_gods/playtest/`
- Fresh templates for a new game: `templates/memory/` (`python tools/new_game.py`)

### Checkpoints

- `scene_checkpoint` at every scene end; `marks_report`, `mechanics_export` and `verify_state` at session close.

## 8. Current Campaign State

- Current scene: Not started
- Present characters: chosen at init
- Important current uncertainties: the party, variants, personas and agendas (all sealed at init)

## 9. Initialization Checklist

- [ ] Read `CORE_RULES.md`, this configuration, `GM_STYLE.md`, and in `rulesets/wyrd_star_new_gods/`: `RULESET.md`, `rules/RULES.md`, `rules/RULINGS.md`, `agents/GM_AGENT.md`, `agents/PLAYER_AGENT.md`, `campaign/primer.md`, and `campaign/quiet_vault_v3.md` §0.
- [ ] Confirm the engine: `session_state` answers (`NO_SESSION` is fine before the first game), and the `wyrdstar` tools include `session_break` (added in engine 0.28). If not, stop and point the user to `TROUBLESHOOTING.md`.
- [ ] Confirm the memory set is fresh (`memory/CAMPAIGN_STATE.md` says "New game").
- [ ] Run v3 §0 in order, taking its **"play with the user"** path wherever it offers two, with campaign id `quiet_vault_v3`:
  - **Style:** ask the user for the six setup choices, offering the defaults, and record them in §5.
  - **Init session**, as §0 directs.
  - **Party:** ask the user which pregen they want to play. Offer the six by name and archetype, using only player-safe material (`primer.md`, the character sheets and profiles, `characters/VOICES.md`). Then roll the other three as §0 directs.
  - The rest of §0 as written: the variant tables, a persona and an agenda for each agent PC (approve or reroll), voice cards, export and verify.
- [ ] If Kesa Orin or Wren Tallow is in the party, ask the user which pronouns to use for them (`characters/VOICES.md` leaves them unset), and record the answer in the profile.
- [ ] Fill in the roster (§3, `memory/CHARACTERS.md`, `memory/CAMPAIGN_STATE.md`) and create the GM-only files (§7).
- [ ] Introduce the agent PCs as characters (names, look, manner; nothing from their personas or agendas), then frame Scene 1.

## 10. Session Record

- Game started: `[DATE AT INIT]`
- Session status: Not Started
- Pending actions: initialization (§9)

## 11. Configuration Changes

Changes to controllers, ruleset or version, permanent house rules, foundational narrative or setting constraints, memory paths or permissions, and other foundational settings require explicit user approval, recorded in `memory/CHANGE_LEDGER.md` with date, field, previous value, new value, approval source and reason.

---

**End of Active Campaign Configuration (tester pack, Quiet Vault v3)**
