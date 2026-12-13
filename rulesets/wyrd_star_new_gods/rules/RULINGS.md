# Rulings Log

Converting the rules into an engine forced a decision wherever the Rules Draft or Quick Start was ambiguous, silent, or said two things. This file records every such decision.

**What this file is.** CORE-001 §8.3 says: when a rule is unclear, use an *explicitly authorized fallback* if there is one, and otherwise ask the user. This table is the proposed set of fallbacks. Each **default** below is the engine's current behavior.

**How it is used**
- **Approved** defaults are *authorized fallback procedures* (see `ACTIVE_CAMPAIGN.md` §4). Agents apply them without asking.
- **Proposed** defaults are not yet authorized. If one comes up and could materially affect an outcome, the agent **asks the user** (CORE §8.3) or applies the default as a clearly labeled, reversible assumption (CORE §9.2) and logs it. Nothing here becomes a permanent house rule unless the user approves it.
- A ruling that is not in this table is a **new ruling**: log it as `RULING-NEW: <question> -> <decision>` in the playtest notes.
- **Approval column:** `approved` (the user has authorized it), `proposed` (waiting on the user), or `settled` (the rules already say it; the engine just follows it). **All `needs decision` rows below start as `proposed`.**
- When the designer decides, update the default and the status here, the engine (search for `RULING:`), `rules/RULES.md`, and the Rules Draft, and record the approval in `CHANGE_LEDGER.md`.

> **Approval record (2026-11-29, CHG-003).** The user approved every row previously marked `proposed` as an authorized fallback **for this playtest only**, keeping the engine default in each case: RUL-01, RUL-03, RUL-04 and RUL-25 individually, and RUL-02, 05 to 11, 13 to 16, 19, 20, 23 and 26 as a group. No default changed, so the engine, `rules/RULES.md` and the Rules Draft needed no edits. Revisit after the playtest; an approval here is not a permanent house rule.

> **Approval record (2026-12-04, CHG-009).** The user (GM) approved RUL-27 to RUL-37 for the playtest on 2026-12-04, from the post-playtest review `playtest/sessions/2026-12-04_QV_S01-S02_review.md` (§2.1 to §2.11). RUL-27, 28, 31 and 32 are implemented in engine 0.26-playtest; the others are table procedure. RUL-27 supersedes the difficulty-1 behavior described under RUL-14 and RUL-17 (a 0-success roll is now a Failure, not a near miss).

| ID | Question | Default used by the engine | Approval |
|---|---|---|---|
| RUL-01 | Does an **attack spell** roll against the target's Defense, or against the spell's own difficulty? The rules say both. | Attack spells and attack workings roll against the target's **Defense** (like a weapon attack, including shield, brace, and extra-attacker modifiers). Non-attack effects roll against the spell difficulty. | approved (playtest) |
| RUL-02 | Do **area effects** (Flare) roll once, against what? | One roll against the **spell's difficulty**, not Defense. The harm applies to every target in the zone (call `apply_harm` per extra target). | approved (playtest) |
| RUL-03 | Does **armor** reduce aether (energy) harm? The rules say armor reduces "each hit". | **No.** Armor applies to weapon harm only. Aether and energy harm ignore it. | approved (playtest) |
| RUL-04 | How much harm does an attack spell do? | The spell's listed boxes (Spark 1 Wound, Flare 1 Bruise, Lightning Lash 2 Severe) **plus extra successes** on a clean success (not for area effects). For a working: boxes = the working's difficulty; kind Wound below level 3, Severe at 3 and up, unless the GM sets `harm_kind`. | approved (playtest) |
| RUL-05 | Do **shields** distinguish melee from ranged? A buckler is "+1 against melee". | Any shield adds its full rating to the difficulty to hit, against everything. The buckler's melee-only limit is not modeled. | approved (playtest) |
| RUL-06 | Does **"each additional attack against the same target in a round raises the difficulty by 1"** count maneuvers and misses? | Yes. Every attack, aether attack, and maneuver against a target counts. It is cumulative (+1, +2, ...) and resets each round. | approved (playtest) |
| RUL-07 | Do **dice penalties stack** (wound penalty, Shaken, Blinded, Spent)? | Yes, each applies separately. | approved (playtest) |
| RUL-08 | How do **Aid and Willpower dice** work in practice? | They are banked on the character and applied to the **next roll that character makes**, then consumed. Aid stacks to +3. Willpower gives +2 dice. | approved (playtest) |
| RUL-09 | **Foe initiative.** Foes have no Mind, Awareness, or Body. | Foes roll their pool. For tie-breaking, a foe's Body is Health minus 5 (minimum 1). Players beat foes on a full tie. | approved (playtest) |
| RUL-10 | When do **Off-balance and Exposed** end ("end of its next turn")? | They expire at the end of the round after the one they were applied. The GM may clear them earlier with `condition` when the target's turn ends. | approved (playtest) |
| RUL-11 | Does **Spent** apply to characters with a small reserve (Soldier and Scout have 2)? | Yes. Anyone with a reserve above 0 becomes Spent when their **uncommitted** reserve reaches 0. | approved (playtest) |
| RUL-12 | Is **Spent** triggered by total reserve or uncommitted reserve? | **Uncommitted** reserve (committed points are unavailable). | settled (RULES R-AE-2) |
| RUL-13 | What does "**pushed**" mean for the Scorpion die? | The GM sets `pushed: true` when a caster deliberately exceeds a comfortable limit (for example a size 3 draw with Capacity 1). The engine does not decide it. | approved (playtest) |
| RUL-14 | What does "**the main roll failed**" mean for tier? | The roll's successes were below the difficulty (a near miss counts as failed). | approved (playtest) |
| RUL-15 | What happens to **drawn points** not spent? | A free draw adds points to the character's `drawn_points` pool, spent before reserve on the next casts. The GM clears leftovers at the end of the scene (they are not tracked automatically). | approved (playtest) |
| RUL-16 | How does **healing** pick boxes? | `heal` removes Wounds first, then Bruises. Severe is only healed when the GM passes `allow_severe`. Mend heals 1 box, Greater Mend 3 boxes. Stabilizing a Dying character is narrated. | approved (playtest) |
| RUL-17 | Can a **near miss** hit? | The engine never applies harm on a near miss. It reports the options and the GM decides, then calls `apply_harm` for the base harm if the hit lands. | settled |
| RUL-18 | **Groups.** How are mook groups tracked? | As one combatant with one Health track (`group: true`). | settled (R-HARM-5) |
| RUL-19 | **Fighting a digital layer** with the engine. | Self track = the character's Health track. Tether = a clock named `tether` (size 4). See R-DIG-6. | approved (playtest) |
| RUL-20 | **Defense for foes** with a shield or armor. | Foes have no shield. A foe's armor is a plain number set in its spec (default 0). | approved (playtest) |
| RUL-21 | **Heavy attacks and AP.** A Heavy attack is a Major plus 1 AP. Can a 3-AP foe attack with a Heavy weapon? | No. A foe needs 4 AP. The engine returns an error. | settled |
| RUL-22 | **Nudge** uses Soul + Spellcraft (per the spell table) while all other spells use Mind + Spellcraft. | Followed as written. | settled |
| RUL-23 | **Edges** from clean successes in attacks. | By default every extra success becomes +1 harm. Pass `edges_spent` to split extras between harm and ignoring armor. Other Edges (push, disarm, gain Position) are narrated. | approved (playtest) |
| RUL-24 | **Initiative reroll.** Is initiative rolled once per exchange? | Once, at the start. Momentum changes the order afterward. | settled |
| RUL-25 | The **guardian** (T1 veteran + Construct) has **2 AP**, but a Standard attack costs 3 AP. As written it can never attack on its own turn. | Its **Sentinel** ability is a free attack (`attack` with `free: true`, Standard weapon "slam", base 2). On its own turn it uses a Light "swat" (2 AP, base 1 Wound). | approved (playtest) |
| RUL-26 | **Foes with several weapons.** Stat blocks list one attack. | A foe may carry several weapons in its spec. The default is one Standard attack of the tier's base harm (2 Wound at T1-T2, 3 at T3, 4 at T4), plus any role harm bonus. | approved (playtest) |
| RUL-27 | **Zero successes.** At difficulty 1 a roll with no successes was a near miss (margin -1), so it could never fail (review §2.1). | A roll with **0 successes is a Failure at any difficulty**. On a near miss (margin -1 with at least 1 success), the GM names the price **before the roll**; the player may counter-propose before rolling, and the GM accepts or vetoes (amended 2026-12-12, see the RUL-27 amendment below). Engine 0.26: `resolve` and `odds` follow this. | approved (playtest) |
| RUL-28 | **AP outside an exchange** (review §2.2). | No AP is spent outside an exchange. Engine 0.26: AP is spent only while an initiative order is active; outside one, Aid and workings cost no AP. | approved (playtest) |
| RUL-29 | **Near miss resolved as a success:** what does it mark for advancement (R-REW-3; review §2.3)? | It marks a **Failure only**. | approved (playtest) |
| RUL-30 | **Raising a rating-0 Ability** (R-REW-3; review §2.4). | Needs **at least 2 marks, including at least one Failure**. Kesa's Persuasion 0 -> 1 from S01 stands (made under the old wording). | approved (playtest) |
| RUL-31 | **Contests** (review §2.5). | **Ties go to the defender** (the side resisting the change). The margin of victory buys Edges as on any roll. Engine 0.26: `contest`. | approved (playtest) |
| RUL-32 | **Banked Aid expiry** (RUL-08; review §2.6). | Banked Aid **lapses at the end of the exchange**, or at the end of the scene if it was banked outside an exchange. Engine 0.26: automatic expiry, plus `clear_bonus` for GM corrections. | approved (playtest) |
| RUL-33 | **Unfamiliarity bump on a working** (R-AE-4; review §2.7). | The bump raises the **difficulty only**. Level and cost stay the same. | approved (playtest) |
| RUL-34 | **Diceless casting** (review §2.8). | Diceless waives the **roll, not the reserve cost**. | approved (playtest) |
| RUL-35 | **Specialties across Abilities** (review §2.9). | A specialty applies **only within its own Ability**. | approved (playtest) |
| RUL-36 | **When Belief Willpower is regained** (R-CHAR-10; review §2.10). | At the **end of the scene that reinforced the Belief**. | approved (playtest) |
| RUL-37 | **Cover, standing down, and Away characters** (review §2.11). | **Cover:** grants Position against ranged attacks. **Stand down:** a Quick action that gives the other side a Society or Empathy opening. **Away:** a character Away from the exchange may Aid by narrating offscreen help (normal Aid limits apply). | approved (playtest) |
| RUL-38 | **Raising Access** (R-CHAR-7, R-REW-2 are silent). | Between sessions, Access +1 costs Boons equal to the **new** rating and needs an in-fiction source (teacher, patron, archive, relic). Learning a spell into the new slot is a separate purchase under R-REW-2. Raising Capacity is not covered. | approved (playtest), the user 2026-12-07 |
| RUL-39 | **Calling a Belief for dice** (R-CHAR-8; player wrap-up 2026-12-10). | Once per session, a player may call each Belief for **+1 die** on a roll where the character acts on it. This replaces the GM's S03-2 table ruling that a Belief call adds no dice. Only Relationships (R-ROLL-10) give more than one die. Marking a Belief (R-CHAR-8) and Willpower regain (R-CHAR-10, RUL-36) are unchanged. Engine 0.27: `belief_call`. | approved (playtest), the user 2026-12-10 |
| RUL-40 | **Advancement marks from contests** (R-REW-3, RUL-31; player wrap-up). | In a contest, the **opponent's successes are the difficulty** for R-REW-3. The contest is a challenging test if that number is at least the Ability's rating. A win marks a **Success**; a loss, or a tie lost to the defender, marks a **Failure**. If the opponent rolled 0 successes, no mark. Engine 0.27: `marks_report`. | approved (playtest), the user 2026-12-10 |
| RUL-41 | **How patron Favor rises** (R-PAT-1 to R-PAT-5). | Completing a patron's charge that was **freely accepted** (not a Demand) earns **Favor +1**, at most once per session. Serving a Demand only clears Debt. Refusing a charge that is not a Demand costs nothing mechanically. | approved (playtest), the user 2026-12-10 |
| RUL-42 | **No cost swaps after a near miss** (RUL-27). | A near-miss cost is settled in one exchange of proposal and answer, then applied. Once applied, neither the player nor the GM may swap it. | approved (playtest), the user 2026-12-10 |
| RUL-43 | **Relationships in play** (R-ROLL-10; the player's rulings, S03-1). | A Relationship can change in a scene at moments of real tension, either because the other character relents or through a social roll against their pool. The three ties at creation are a starting count, not a cap. | approved (playtest), the user 2026-12-10 |
| RUL-44 | **Spent on commit** (R-AE-2, RUL-11, RUL-12; clarification, not a new rule). | R-AE-2 counts uncommitted reserve, so a commit that leaves 0 uncommitted reserve makes the character **Spent**. Engine 0.27 applies it (fixes S03 playtest note 3). | approved (playtest), the user 2026-12-10 |
| RUL-45 | **Patron audience** (R-PAT-2). | Asking a patron for an audience (counsel, no power invoked) costs **no Debt**. GM table ruling, S03-6. | approved (playtest) |
| RUL-46 | **Edges as leverage** (Edges; social rolls). | An Edge gained from an earlier read gives **+1 die** as leverage in a later social roll against the same character. GM table ruling, S03-5. | approved (playtest) |
| RUL-47 | **When a spoken bargain binds** (geas). | A spoken bargain binds as a geas **only once the player confirms it** as binding. GM table ruling, S03-5. | approved (playtest) |
| RUL-48 | **Aether Sight supporting your own read** (Aether Sight; Sensing). | Casting Aether Sight in support of your own Sensing read costs **1 reserve for +1 die**, with no separate roll. GM table ruling, S03-5 (offered, not used). | approved (playtest) |
| RUL-49 | **Credible source as Aid** (R-ROLL-7; R01 S01-2 B17, RULING-NEW). | A credible source the PC can draw on (someone who remembers, a record, a recording) gives **+1 die as Aid**, within the +3 bonus cap (R-ROLL-7). From R01, where Hob's remembered sounds of the guardian's phrase aided a Languages attempt. | approved (playtest), the user 2026-12-12 |
| RUL-50 | **Belief calls reset per play session** (RUL-39; R01 S02-3 B28, RULING-NEW). | RUL-39's "once per session" means **once per play session**, even when one engine session spans two play sessions. Engine 0.28: `session_break` resets the calls. | approved (playtest), the user 2026-12-12 |
| RUL-51 | **Banked Belief dice lapse** (RUL-39; R01 S02 close, RULING-NEW). | A Belief die banked by a call and not used by the end of the play session **lapses**. Engine 0.28: `session_break` clears it and lists it. | approved (playtest), the user 2026-12-12 |
| RUL-52 | **Specialties apply only to their subject** (R01 S02-5, RULING-NEW). | A specialty applies only to the subject it names. Lore's archive specialty does not cover a live map or a working chamber. | approved (playtest), the user 2026-12-12 |

> **Approval record (2026-12-10, CHG-037).** On 2026-12-10, after the Quiet Vault v2 player playtest, the user approved RUL-39 to RUL-44 for the playtest. RUL-45 to RUL-48 record the GM's S03 table rulings as proposals for the user to decide. Two questions were deferred with no ruling: committing more reserve than is available, and talents (gaps 8 and 9 below).
>
> **Approval record (2026-12-11, CHG-067).** The user approved RUL-45 to RUL-48 for the playtest, for use in the agent-only runs.
>
> **Approval record (2026-12-12, CHG-080).** The user approved RUL-49 to RUL-52 and the RUL-27 amendment below for the playtest on 2026-12-12, from R01's scores (`playtest/runs/R01/RUN_SCORES.md`, "Decisions for the user").
>
> **RUL-27 amendment (2026-12-12, CHG-080).** The near-miss price is set before the roll: the **GM names the near-miss price** before the dice are rolled. The player may counter-propose a different cost before rolling, and the GM accepts or vetoes it. Once the dice are rolled, the cost can't change (as RUL-42). This replaces RUL-27's "the player proposes the cost" after the roll; the rest of RUL-27 stands.

## Gaps found in the rules while writing the engine

These are rules questions the engine could not answer and that deserve a designer decision:

1. **Attack spells vs Defense** (RUL-01). The biggest one: it decides how good casters are in combat.
2. **Armor vs energy** (RUL-03). Decides whether Lightning Lash and Spark bypass armor.
3. **Foe stat blocks have no Mind, Awareness, or Body**, so initiative and tie-breaks are improvised (RUL-09).
4. **"Pushed"** is undefined (RUL-13).
5. **Position** is not a tracked state in the rules. The engine takes it as a parameter.
6. **A 2-AP foe cannot make a Standard attack** (RUL-25). Constructs lose 1 AP, and the damaged guardian has 2. Either Constructs keep AP 3, or their attacks are Light, or the Construct template needs rethinking.
7. **No foe damage values.** The tier base table gives pool, Defense, Health, and AP but no weapon harm. The engine uses a default (RUL-26).
8. **Committing more reserve than is available** (S03 playtest note 3). Open, deferred 2026-12-10: no ruling. The S03-3 table workaround (a partial commit) is not a precedent.
9. **Talents** (R-REW-2 prices them but never defines them; S02 playtest note). Open, deferred 2026-12-10: no ruling.
