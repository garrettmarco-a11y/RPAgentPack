# The Quiet Vault, v3 (GM-only)

> **GM-ONLY. Player agents and the player must not read this file.** It holds the truth, variant tables, agendas guidance, foe notes and Scorpion conditions.

- **Status:** Approved by the pack author, 2026-12-10. v2 (`quiet_vault_v2.md`) and v1 (`quiet_vault.md`, `quiet_vault.json`) ship unchanged as reference; v1 is still the source for foe stats.
- **Date:** 2026-12-10. **Drafted by:** the GM agent.
- **Engine:** 0.28-playtest (`session_break`). Rulings RUL-01 to RUL-52 apply, with the RUL-27 amendment; read any "if approved" below as approved.
- **Sources:**
  - `quiet_vault_v2.md` (the base) and `quiet_vault.md` (v1, for the Dive, the rival and the hooks).
  - Two earlier playtests of v1 and v2, and their reviews (kept by the pack author; not in this pack).
  - `GM_STYLE.md` v1.2 (now v1.3, which applies), `PLAYER_PERSONAS.md`, `setting/AGENDA_TABLES.md`, `setting/LORE_CANON.md` (LORE-001 to LORE-025).
  - `campaign/quiet_vault_npc_voices.md`, `characters/VOICES.md`, `rules/RULES.md`, `rules/RULINGS.md`.

**What changed from v2, and why.**
- **Same story, two sessions.** v3 keeps v2's story, truth, variants and choices. It is cut to two sessions because both playtests ran long: QV2 needed three sessions, and its first session never got past the gate.
- **Session 1 is the ridge and the gate. Session 2 is the facility.**
  - v2's flooded corridor and relay become one scene.
  - The curator's downtime scene can fold into the core scene.
  - The exit complication becomes its own conditional scene.
- **Any four of the six pregens can play.** Every scene has a route in for a party without a given Ability or patron.
- **The exit hunter is fixed by variant, not by GM choice.** In A2 it is always the Inquisitor; in A1 at Attention 3 it is Warden Teague if any of that Attention came from magic, and otherwise the lord's reeve or men. Both hunters are Ordo Lividus.
- **The rival is a sealed variant** (Table E).
- **Session init adds four sealed choices:** the party, the personas, and each agent PC's secret agenda, plus the variants.
- **Canon applied:** the Magi orders, the Evernight eras and the name rule. §1's scenario truths are labelled as this campaign's own. Si'lot's binding is provisional. No lore proposals remain (lore review, CHG-057).
- **NPCs play to their voice cards,** which apply the playtests' lessons: NPCs push back, are not uniformly sharp, and don't give information away.

---

## 0. Session init

Do these in order. Every `sealed_choice` result is written only to `memory/gm_only/`: the sealed ledger, plus a line in `memory/gm_only/SEALED_ROLLS.md` giving the roll_id and what it governs, never the reasoning. To players, report only "sealed choice <roll_id> exists, verified: yes/no". Never reroll a roll_id, never change a result, and never hint at one outside the fiction.

**Campaign id.** Use `quiet_vault_v3` for play with the user. For an agent-only run, use `quiet_vault_v3_<run id>`, so its advancements never carry into another run.

### 0.1 Before any choice

1. **Style.** Confirm the six Style setup choices in `ACTIVE_CAMPAIGN.md` (voice preset, person and tense, humor, agent PC presence, content intensity, difficult players). For play with the user, ask for any that are unset. An agent-only run takes the run's own settings, or the defaults.
2. **Init session.** Call `session_new` with name `QV3 init`, the campaign id, and all six pregens as the party. A sealed choice needs a session file.

### 0.2 The sealed choices

**a. Which four pregens play** (skip it if the run's scenario fixes the party).
- **Agent-only run:** one `sealed_choice`, roll_id `qv3-init-party`, over the 15 four-PC combinations (labels such as `garrick+halloran+mirelle+wren`).
- **Play with the user:** the user picks their own PC, not sealed. Then `qv3-init-party` chooses the other three from the 10 combinations of the remaining five, unless the user picks them. Write the user's PC into every label, so each option is a whole party of four (with Mirelle: `mirelle+garrick+halloran+wren`, `mirelle+kesa+tobin+wren`, and so on).
- Then call `session_new` again, named `QV3 S01`, with the campaign id and `party_from_sealed_choice: "qv3-init-party"` instead of `party` (engine 0.27, CHG-059).
  - The engine verifies the sealed ledger, takes the party from the choice, then archives the init session as `previous_N/`, including the choice's sealed record. Labels may use first names, as above, or full pregen ids.
  - The result's `party_source` (roll_id, sealed entry hash, `archived_with`) is recorded in the new session's first ledger event, so `verify_state` covers the link. Note the `archived_with` folder next to `qv3-init-party` in `SEALED_ROLLS.md`.
  - If the scenario or the user fixes the whole party, skip the choice and pass `party` as usual.

**b. Variant tables** (§2). One `sealed_choice` each, in order: `qv3-init-A-camp`, `qv3-init-B-shell`, `qv3-init-C-cell`, `qv3-init-E-rival`. Table D is optional: roll `qv3-init-D-layout`, or skip it for D1. Record the live rows in `memory/gm_only/TRUTHS.md`.

**c. Personas** (`PLAYER_PERSONAS.md`). Each agent PC gets one; the user's PC gets none.
- **Agent-only run:** the run names the personas it needs (at most two difficult ones). If it names none, use the four ordinary players.
- **Play with the user:** the four ordinary players, plus any difficult ones the user opted in to at setup. These are assigned once and hold for the campaign.
- **Assigning:** one `sealed_choice` per agent PC, in party order (`qv3-init-persona-<pc id>`), over the personas not yet assigned.
- Record the results in `memory/gm_only/PERSONAS.md`.

**d. Secret agendas** (`setting/AGENDA_TABLES.md`, by archetype).
- **The roll:** one `sealed_choice` per agent PC over entries `1` to `6`, roll_id `qv3-s1-agenda-<pc id>`.
- **Approve or reroll** per `GM_STYLE.md`. Reroll as `qv3-s1-agenda-<pc id>-r2` (`-r3` and so on) if the entry can't work this session. In particular, reroll if its `[needs: ...]` tag has nothing to match in §7's table for the live variants.
  - **Town-tagged entries** have no town in v3's scenes, so reroll them unless the run adds a town prologue.
  - Entries tagged `[needs: Magi presence]` work in Session 1 only through the hook giver. In Session 2 they work only in A2, or in A1 if Attention reaches 3 with at least one point from magic.
- **Record** the goal, the motive (tied to the PC's own Belief or Relationship) and the limit in `memory/gm_only/AGENDAS.md`.
- **Session 2** rolls new agendas as `qv3-s2-agenda-<pc id>`.

### 0.3 After the choices

1. **Voice cards** (GM_AGENT.md §1, "Voice cards at setup"). Copy each played pregen's card from `characters/VOICES.md` into its profile, and the NPC cards (`campaign/quiet_vault_v3_npc_voices.md`) into `memory/gm_only/NPC_VOICES.md`.
2. **Export and verify.** Call `mechanics_export`, then `verify_state`. Log notes before exporting.
3. **Read the results** with `sealed_inspect`, and run the scenario from them.

**Session 2 init.** Continue the same engine session; don't call `session_new`. First call `session_break` (engine 0.28, label "Session 2 init"): it resets Belief calls and clears unused banked Belief dice (RUL-50, RUL-51), and lists any other bonuses still banked. Then roll the new agendas and keep the personas. If the engine session has to be restarted, call `session_new` with the same campaign id, so advancements carry.

---

## 1. Scenario truths (this campaign only; not setting canon)

These are v2's GM-only truths for this one facility, with canon applied. Nothing here is setting canon, and nothing here is to be promoted to `LORE_CANON.md` without the user's approval.

- **The ruin** on the Hollow Ridge is an **Ancillian relay facility**, one node of the **Ancil**. It was evacuated in haste during a war with an enemy this scenario leaves unnamed. This is one facility's story; it doesn't change LORE-001 (the Ancillians faded out of relevance).
- **Si'lot is the splinter:** a sliver of a Yisha, bound into the facility as its "prime functionary". Its cell is the black umbrite core. It knows nothing after the evacuation.
  - **Provisional (may change in play):** everything about how, when and by whom Si'lot was bound. The scenario makes no era claim for it, and play may revise it. Its "binders" are whoever bound it; who they were is not fixed.
- **"Si'lot" is probably not its true name** (LORE-020). A true name can be learned in play (LORE-024). Si'lot's can be recovered from **Ilyra's records**: the story of the cell she holds in the Relay Echo (the Dive).
- **The wards are failing.** The tremors were the core's shielding straining. Si'lot is bound but **listening**: it watches every Gifted who enters, and wants out, or at least to know what became of its binders.
- **The seal at the gate** is powered by an aether storage cell in the gatehouse's exterior shell (Table C).
- **The planning table** monitors the Layers along a segment of the **Secluded Path**.
  - It recorded the storm in the layers (LORE-004), which it calls "the intrusion".
  - **This relay's archive reaches back into the Sidereal era** (GM-only scenario truth, not canon). A trace of that era is here for anyone who looks: a Warlock's patron errand (LORE-025) can be served in this facility.
  - The last broadcast warns: "Do not open the Path."
- **The adventure's question** is what to do with what the party finds, and that now includes Si'lot.

Si'lot and the v1 truths reconcile as in v2 §1 (bound, listening, never lies outright, offers a bargain, Hunger/Adaptive only if fought). That table is unchanged.

**The Magi in v3:**
- **The Inquisitor** is **Ordo Lividus**, the black order: the Inquisition, and the strike force against significant threats (LORE-016, LORE-017).
  - **Her mission is the waking ruin**, a significant threat. She comes from the lowlands, on her superior's orders.
  - She finds the rebels (A2) on a site of Magi interest, and **detains them for obstructing a Magi action at the site.** There is no treason charge and no deal with the lord.
  - If she meets an unsanctioned caster, she notes them for **Ordo Ravus** (the greys' business, LORE-016) rather than arresting them, unless there is real magical danger (possession, reckless spellwork).
  - Her four mercenaries are **Cohors Ferrea** out of uniform. Cohors Ferrea is Lividus's mundane arm and not an order (LORE-017, LORE-018). By LORE-021, Cohors Ferrea may recruit off-duty militia and veterans, so a veteran PC may know the type.
  - **Her own opinion,** not a fact about the orders: she resents cleaning up "the dirty work other orders leave behind".
- **Warden Teague** is also **Ordo Lividus.** "Warden" is Teague's own title, not an office.
  - Teague comes for **the ruin's signature as a magical danger**, never for a brawl (§2, Attention).
  - Arresting a hedge caster is the greys' business (**Ordo Ravus**, LORE-016). Teague notes one, and may say so.
- **Banren's church** is an unofficial branch of the Magi. A Banren shrine-keeper isn't treated as an unsanctioned caster (LORE-008), but that doesn't protect them from a Lividus action.
  - A shrine can forward records to **Ordo Fulvus**, Banren's recordkeepers and explorers (LORE-022).
  - A Magi order can credit a find to a scholar, which may reopen the academy to one who left (LORE-023).
- **The Magi surveyor** of the Magi's-request hook is unnamed, offstage, and of **Ordo Fulvus** (explorers).
- **House Ilkan:** the old lord and the new "Lordling" share the house name Ilkan. The Lordling has not been portrayed; give him no traits beyond that.

---

## 2. Variant tables

Equal weights. Changes from v2 are marked **(v3)**.

### Table A. Who camps on the ridge (`qv3-init-A-camp`)
Options: `A1 desperate villagers`, `A2 court-trained rebels`.

**A1: desperate villagers.** As v2. The scavenger crew of **Ansel Pike**, a farmer who lost his land to the tremors and needs salvage to pay a debt. Desperate, not cruel.
- He talks and trades once shown respect, usually too cheaply (his card).
- He won't name his creditor, and won't give his crew's names to the Magi or the lord.
- A fight strains Beliefs; a deal earns Standing. Loud violence raises Attention by 1.

**A2: court-trained rebels posing as trappers.** As v2.
- **Who:** a disciplined band (alert lookouts, smokeless fires, spears and slings, a dozen or more). The leader is **Bastian**, passed-over kin of old Lord Ilkan, against the new "Lordling" (both of House Ilkan; see §1). His confidant is the old man **Hollis**, who tends the sick.
- **Their stance:**
  - They distrust the Magi. Subtle questions get stony silence, not lies.
  - They admit treason and deny banditry.
- **Court manners show** to anyone who looks:
  - Awareness or Persuasion, by anyone who has been near a court.
  - Halloran's learning.
  - A Garrick who remembers old Ilkan.
- **A2 means the Inquisitor arrives** at the exit (§6, Scene 6).

### Table B. The crack and shell (`qv3-init-B-shell`)
Options: `B1 sealed, credentials needed`, `B2 open, guardian awake`.

**B1: sealed, credentials needed.** As v2.
- **The setting:** a shell of metal slivers closes the crack like an iris. Before it lies a bare rectangle of dead ground: the guardian's scan zone.
- **The phrase:** the guardian answers an **Ancillian command phrase** spoken from the dead ground, or from its edge in the disc's view: the speaker needn't stand on it (R01, S01-2; approved 2026-12-12, CHG-084). Mind + Languages, difficulty 2. It accepts an **archivist** and treats everyone else as "civilians". A second difficulty-2 test finds the phrase for "attendants", and the iris dilates.
- **(v3) Routes for a party with no Languages.** Each costs more, and none is free:
  - Mind + Lore (Ancillians) to reconstruct the phrase: difficulty 3, an unfamiliarity bump (RUL-33 in spirit).
  - A sensing working to read the guardian's scan as it fires: Soul + Working, level 2. It gives +1 die to a later attempt, or lowers one test to difficulty 2.
  - **In C1:** returning the cell to the seal by gesture and offer. That is what the QV2 party did: "That one is empty. This one is full."
- **The scan zone** can also be read and avoided (Wren's Survival, or anyone's Awareness), but the iris won't open without the phrase or the cell.

**B2: open, guardian awake.** As v2.
- **The guardian:** the shell is jammed open, and the damaged guardian stands at the gate with **Sentinel**.
- **The exchange:** v1 Scene 2, with a **Disable clock (4)** filled by Mind + Lore, Technology or dead-language command words at difficulty 2. Maneuvers and Aid help; heavy attacks fill **Collapse (4)**.
- **The phrase:** the B1 command phrase also works here, by any of the routes above.
- **(v3)** No pregen has Technology. Mind alone may still try it (difficulty 2). A soldier or scout can fill the clock with maneuvers that open the guardian's patched armour (Pinned, Off-balance, then a Lore or Spellcraft follow-up).

### Table C. The leaking buried cell (`qv3-init-C-cell`)
Options: `C1 present`, `C2 absent`.

**C1: present.** As v2.
- **What happened:** three of the camp's people pried the **power cell** from the seal housing, and it ruptured. It is buried in rags, in a shallow, obvious hole past the camp.
- **The sick:** lightheaded, vomiting, a fever night, a false recovery, then fever again; burn-like marks on their hands.
- **(v3) Routes to the cause.** Any one will do; each is one roll, and a failure moves the fiction on rather than repeating:
  - Soul + Sensing (difficulty 1).
  - Mind + Lore (Ancillians) names a ruptured aether storage cell (Attention +1).
  - *Aether Sight*.
  - Mind + Medicine on the symptoms ("a burn, not a fever").
  - Mind + Survival or Awareness on the disturbed ground and the digging tracks.
- **Lifting it bare-handed:** Body + Resolve, difficulty 3.
- **Healing:**
  - Curing the camp's sick is a **level 3 working** (the QV2 ruling) or a long Medicine treatment, after the cell is dealt with.
  - *Mend* treats one person.
- **Repair or return:** Si'lot's workshop can repair the cell (Session 2), after which it goes back in the seal.
  - Drawing on it instead is a free draw: **Relic** Scorpion, and the sickness spreads.
  - In QV2 the party drained it, returned it before going in, and the guardian stood aside. That route stays open.

**C2: absent.** As v2. The cell is still in the seal, cracked but not leaking. There is no sickness in camp. The workshop repair is a maintenance request from Si'lot.

### Table D. Interior layout (optional; `qv3-init-D-layout`)
Options: `D1 as surveyed`, `D2 the old line`. As v2. Skip it to use D1.

### Table E. Who else wants the ruin (v3; `qv3-init-E-rival`)
Options: `E1 nobody else`, `E2 Corvin Ashe`.
- Under v2 the rival was a GM choice ("use only if neither the Inquisitor nor the veil hunter comes"). Now it is sealed.
- **E2** means Corvin Ashe and crew are on the ridge's far side and reach the facility during Session 2.
  - If Scene 6 brings the Inquisitor or Teague, Ashe withdraws before the exit and is not met there.
  - Ashe may still be met inside.

### Attention (R-REW-4)
- **Starts at 0.**
- **+1 each:** loud violence on the ridge; identifying the cell by Lore; a Circle 3 working; a tier-2 or higher Entity Scorpion; open lawbreaking.
- **+2:** freeing Si'lot.
- **Magic points:** the cell identified, a Circle 3 working, an Entity Scorpion and freeing Si'lot are magic. Loud violence and open lawbreaking are not. Track which points are which.
- **At 3,** in A1 only:
  - If at least one point came from magic, **Warden Teague** comes to the exit.
  - Otherwise the **lord's reeve or men** respond: a mundane matter, run as the lord's business.
- In A2 the Inquisitor comes whatever the Attention.

---

## 3. Interior

As v2 §3 (D1), rooms 1 to 7, and v2 §3.1 (the broadcast, the voice of Engineer Ilyra). Unchanged, apart from these notes:
- **Opening framing for the players:** use v2's first sentences. Keep the splinter out of it.
- **The workshop's aether leakage** clears the area while the repair runs. It is real danger to anyone who stays: harm as the GM sets (R-HARM).
- **(v3) Opening the second iris:** Mind + Technology (difficulty 2; Mind alone for this party), Mind + Languages on the symbols at difficulty 2, or Si'lot opens it once the relay has power.

---

## 4. Si'lot

Portray it as in v2 §4 (its appearance, its three-stage arc, and what it wants, offers and won't do) and its voice card.

**v3 notes:**
- **Its binding is provisional (may change in play)** (§1). Play it as bound, without fixing how, when or by whom.
- **It knows nothing after the evacuation.** "What are Magi?" stands. It doesn't know the Evernight's eras by those names, and it calls the storm in the layers "the intrusion".
- **The stranger test:**
  - **Free to strangers who have done maintenance:** safe passage, the map sketch, and plain answers about the facility's rooms.
  - **Not free, ever:** technical documentation, the Path, its true name.
  - **The half-offer** goes to the most Gifted PC (the highest Soul + Working) and costs a Belief test to press.
- **The half-offer is not a menu.** It stops mid-sentence. A PC who presses gets protocol, not a price, until the facility's fate is on the table (Scene 5).

---

## 5. Cast

As v2 §5. Foe stats from v1 templates; add mid-session foes with `add_combatant`; use `contest` for opposed rolls (ties go to the defender, RUL-31; marks by RUL-40).

| Who | Template | v3 change |
|---|---|---|
| The Inquisitor (Maren Vosk) | v1 `veil_hunter` (T2 veteran + Skirmisher + Leader), as a Caster | Ordo Lividus; from the lowlands; here about the waking ruin. Mind + Awareness 4 dice; social contest pool 5 |
| Her mercenaries (four) | T1 mook + Thug (group) | Cohors Ferrea out of uniform |
| Warden Teague | v1 `veil_hunter` | Ordo Lividus ("Warden" is Teague's own title). A1 only, at Attention 3 with a magic point |
| Corvin Ashe | v1 `rival`, `rival_crew` | Table E2 |
| Ilyra's Echo | v1 `echo` | Only in a Dive |
| Si'lot | v1 `splinter` | Only if fought, or freed badly |
| The guardian | v1 `guardian` | B2 at the gate; inside only if the facility is threatened |
| The camp (A1 crew or A2 band) | v1 `scavengers` | Leader as a T1 veteran only if needed |

**NPC play (v3).**
- Each named NPC plays to their card in `quiet_vault_v3_npc_voices.md`: ratings, blind spots, how they refuse, and what they won't trade. A dull or ordinary rating means the NPC misses things and acts on partial information.
- **Push back.** An NPC refuses in the way their card says, and holds that refusal until moved by a roll, leverage or a real change in the situation. Clever argument alone doesn't move them.
- **Information is not free.** Apply the stranger test before any NPC gives something without a roll or a price.
  - Hollis's guest-right (shelter, a meal) is free to strangers. His leader's name is not.
  - Ansel trades once he's shown respect, but never names his creditor.
  - Bastian goes silent rather than lie.
  - The Inquisitor gives nothing free. Out-argued (Mind + Society or Soul + Persuasion against pool 5), she lets slip her own view of the dirty work other orders leave behind, and may let the party ride along. She never releases detainees to a non-Magi.
  - Si'lot: as in §4.

---

## 6. The two sessions

A numbered scene is the scenario's unit; the GM may play it as several table scenes at natural breaks. Each exchange runs three rounds or fewer. One roll per question: on a failure the fiction moves on. Don't reroll the same question a day later (QV2 S01-4).

**Archetype key:** Scout (Wren), Soldier (Garrick), Scholar (Tobin), Cleric (Halloran), Warlock (Mirelle), Sorcerer (Kesa).

**Any four of the six:** only Garrick and Wren are non-casters, so every party of four has at least two casters. No scene needs a specific pregen; each lists its routes.

### Session 1: The ridge

**Hooks (from v1):** the Magi's request (the surveyor is Ordo Fulvus), the lord's need, or the church's rumor (Banren's shrine has heard that something old sleeps in the ruin). Tie each PC through their sheet's `hook` field.
- **Play with the user:** they choose the party's commission.
- **Agent-only run:** the run names it. If it doesn't, use the lord's need, which three pregens' hooks name.

#### Scene 1: The ridge (required)
- **Purpose:** meet whoever camps on the ridge and get to the ruin's mouth. In C1, find out what is making the camp sick.
- **Likely player goals:** reach the gate without a fight; learn who the campers are; help or use the sick; trade for knowledge of the ridge.
- **Variants:**
  - Table A sets the camp.
  - Table C sets the sick and the buried cell (C1) or none (C2).
  - E2: Ashe's crew has left tracks on the far side. Wren-type tracking reads them. No meeting.
- **Approaches:** talk, sneak, trade or ambush (R-AMB-1/2).
  - **Tells:** hidden fires, lookouts, tracks. Awareness is difficulty 2 by day.
  - **Social:** Persuasion; Deceit; contests against the leader's pool (RUL-31, RUL-40).
  - **The sickness:** see Table C's routes.
- **Engages:** Scout (approach, tracks, the scan zone), Soldier (lookouts, the old lord, a fight if it comes), Cleric (the sick, Medicine, *Mend*), Warlock (bargains, glamour), Sorcerer (sensing the cell, the cure working), Scholar (naming the cell; the Lordling and the old lord's history by Lore).
- **What changes state:**
  - The camp's disposition: friendly, wary or hostile.
  - The cell: buried, carried, drained or returned.
  - The sick: tended or not.
  - Attention: loud violence +1; Lore on the cell +1.
  - Standing with the camp.
  - In A2, whether the band trusts the party enough to be warned about the Magi.
- **Skippable?** No. The C1 thread inside it can be short in C2.

#### Scene 2: The gate (required)
- **Purpose:** get past the guardian and the shell into the breach.
- **Likely player goals:** read the guardian; find the phrase; return the cell (C1); fight or disable it (B2).
- **Variants:** Table B (B1 phrase or B2 exchange); Table C (whether the cell can be offered back).
- **Routes:** see Table B. Parties without Languages: Lore at difficulty 3, a sensing working, or the cell in C1. In B2, the Disable clock by maneuvers and follow-ups, or a fight that fills Collapse.
- **Engages:** Scholar (Languages, Lore), Cleric (Lore, archives), Soldier (B2 exchange, holding Sentinel's zone), Scout (the dead ground, the scan pattern), Sorcerer and Warlock (reading or recharging the cell, a sensing working).
- **What changes state:**
  - The guardian: stood down or disabled.
  - The iris: open.
  - Collapse: heavy attacks fill it.
  - The cell: returned to the seal, or carried inside for repair.
  - Who among the PCs the guardian treats as "archivist" or "civilian".
- **Skippable?** No.

**Stopping point.** Session 1 ends at whichever comes first: the party passes the iris into the breach, or night falls with the gate still unpassed and the party back at the camp.

**Resume point.** Record these in CAMPAIGN_STATE.md (player-safe), and the GM-only parts in TRUTHS.md:
- where the party is: in the breach, or at the gate;
- the time of day;
- the cell's state and where it is;
- the camp's disposition;
- Attention;
- Collapse;
- any promise made to the camp.

Session 2 opens there.

### Session 2: The facility

#### Scene 3: Into the dark (required; v2 Scenes 3 and 4 merged)
- **Purpose:** cross the flooded corridor, power the relay, hear the broadcast, reach the planning room, and meet Si'lot as attendant and then functionary.
- **Likely player goals:** a safe way through the water; power for the relay; read the planning table; learn what the place was.
- **Variants:**
  - D1 or D2 sets the rooms.
  - C1: the cell may still be in the party's hands.
  - E2: Ashe's crew enters behind the party.
- **Content (v2 rooms 1 to 4):**
  - **The flooded corridor:** dark water, the closing iris, the guardian's trail. Light needs Mind + Awareness at difficulty 3, or 2 with light.
  - **The aether-rich water** invites a **free draw:** risky, with a **Relic** Scorpion; Circle 1 triggers on a 1. Choosing not to draw is a Belief moment.
  - **The two empty cells:**
    - A working at difficulty 2 each charges them. Any caster can do it; it is the unfamiliarity bump.
    - Soaking them in the corridor's water works too, in hours, with no roll (the QV2 ruling).
    - A near miss's price is the broadcast blaring through the whole structure.
  - **The second iris:** see §3.
  - **The planning table:** Mind + Languages (difficulty 1) on its symbols. It shows the map, a few seconds behind.
- **Engages:** everyone. The water suits casters (the draw), Scouts and Soldiers (crossing, lights, the trail); the relay suits casters; the planning table suits the Scholar and the Cleric.
- **What changes state:**
  - The relay's power.
  - The broadcast heard and translated.
  - Si'lot moves from attendant to functionary.
  - Any draw and its sealed Scorpion.
  - A Discovery: the map sketch (allowed, if the party asks).
- **Skippable?** No. It can run short: a party that drained and returned the cell in Session 1 crosses quickly.

#### Optional extension: The Dive (v1 Scene 4; v2 Scene 4 option)
- **Purpose:** speak with Ilyra's Echo in the **Relay Echo** (Fidelity 2; the Law that names have power, +2 dice against what a name names; Tether clock 4). She holds the map and the story of the cell.
- **Entry:** Soul + Sensing at difficulty 2 (R-DIG-1). Anyone can try. Only Kesa has Sensing above 0 among the pregens, so the party may Aid.
- **Variants:** in E2, Ashe reaches the sleeping bodies during the Dive. Rooting needs Soul + Sensing, difficulty 3.
- **Engages:** casters, and anyone with the nerve. The bodies left behind need a guard (Soldier, Scout).
- **What changes state:** the story of the cell learned, and with it Si'lot's true name (§1); Self harm; Tether; Entity Scorpions in the layer (difficulty −1, one Circle higher).
- **Run it only if** the players choose to Dive.

#### Scene 4: The curator (skippable; v2 Scene 5)
- **Purpose:** the downtime scene on the walkway while the workshop repairs the cell (C1), or does Si'lot's maintenance (C2). Si'lot talks as curator: the Ancil, the Path, the enemy and the binders. Mind + Lore (Ancillians) at difficulty 1 explains the Secluded Path.
- **Likely player goals:** learn what this place was and what Si'lot is; make sure the way out is real; hear the half-offer.
- **Variants:** C1 or C2 sets what the workshop does.
- **Engages:** Scholar and Cleric (questions, Lore), Warlock (bargains, names), Sorcerer (the half-offer, if most Gifted), Soldier and Scout (the way out, the guardian's route).
- **What changes state:**
  - What the party knows.
  - Si'lot's attitude.
  - Whether the half-offer was pressed.
  - The cell repaired.
- **Skippable?** Yes. If time is short, fold Si'lot's talk into Scene 5 as it leads them to the core, and let the repair finish offstage.

#### Scene 5: The core and the seal (required; v2 Scene 6)
- **Purpose:** decide what to do about Si'lot and its failing cell, return the repaired cell to the seal (C1), and get out.
- **Likely player goals:** one of the four choices below, or a mix the table makes.
- **The choices** (as v2):
  - **Free it.** The bargain: a Gifted is inducted or carries a portable vessel. Favor 1 with the Yisha, with obligations. Attention +2. The facility goes dark. It may betray them later, never with an outright lie.
  - **Destroy it.** A Grand-scale ritual against the core: a Rite clock, with Entity Scorpions one Circle higher. Si'lot resists with the facility (+1 die there). Success kills the facility and earns Standing with the Magi.
  - **Reseal it.** Restore the core's shielding: a Rite clock of 4, with Si'lot's help. It stays curator, grateful.
  - **Promise and leave.** Return the cell, promise to seek the fate of its binders, take the sketch, and go. The wards fail within a season unless someone returns.
- **(v3) Routes for a party without Rites:**
  - **Reseal or Destroy:** Soul + Rites fills the Rite clock. Without Halloran, Soul + Working or Mind + Spellcraft fills it at +1 difficulty. Si'lot's help (Reseal only) gives +1 die. In QV2, a level 3 working with Si'lot's pattern did the sealing.
  - **Free:** a Gifted must accept induction or carry a vessel. Every party of four has at least two casters.
- **Engages:** everyone. Casters and the Cleric (the clock, the bargain); Scholar (what the core is); Warlock (names, a clause in the bargain); Soldier and Scout (Si'lot's auto-construct if things go wrong; the way out).
- **What changes state:**
  - Si'lot's fate.
  - The facility (lit, dark or sealed).
  - Attention.
  - Favor or Standing.
  - The seal and the cell.
  - The core shield: passing it risks an **Entity** Scorpion one Circle higher.
- **Skippable?** No.

#### Scene 6: The exit (conditional; v2's exit complication)
- **Runs if:** A2 (the Inquisitor); or A1 with Attention 3 or more, with at least one point from magic (Warden Teague; without a magic point, the lord's reeve or men); or E2 with Ashe not yet met or dealt with. Otherwise skip it, and close at Scene 5.
- **Purpose:** someone else reaches the facility as the party leaves.
- **What happens:**
  - **A2:** the Inquisitor arrives from the lowlands with four Cohors Ferrea, on her superior's orders about the waking ruin. She has found the rebels on the site and detains them for obstructing a Magi action. She has taken Hollis and two others; Bastian is not among them.
  - **A1, Teague:** Teague comes for the ruin's signature as a magical danger.
  - **A1, no magic point:** the lord's reeve or men come about the trouble on the ridge. They are a mundane matter, with no Magi.
  - **E2, Ashe:** Ashe wants the cache, and bargains only if outgunned.
  - **Si'lot's reaction:** "What are Magi?" It offers the auto-construct, and seals the facility once the facility is threatened, with or without the party inside.
- **Likely player goals:** avoid a fight; bargain for prisoners or passage; keep the find from the Magi; hide a caster.
- **Engages:** Warlock and Cleric (talk; a Banren shrine-keeper isn't treated as an unsanctioned caster, LORE-008, but that doesn't protect them from a Lividus action), Scholar (what to keep out of the report), Sorcerer (staying unseen as an unsanctioned caster, LORE-007), Soldier (the mercenaries, and LORE-021's veterans), Scout (the way around).
- **What changes state:**
  - The prisoners' fate.
  - Standing with the Magi, the lord or the rebels.
  - What the Magi learn.
  - Whether the facility is sealed.
  - Any arrest.
- **Skippable?** Yes, when its conditions aren't met.

**Possible endings** (Scene 5's choice × Scene 6):
1. Resealed and left quietly.
2. Resealed, with the Inquisitor or Teague told, or not told.
3. Freed: a PC carries Si'lot out, and the Magi notice (Attention).
4. Destroyed: Standing with the Magi, and the facility dead.
5. Promised and left: the wards fail within a season.
6. Any of these with the rebels taken, freed by bargain, or escaped.

---

## 7. GM reference: affordances in the existing fiction

**Reference only.** This lists where v3's own fiction *allows* each thing. It is for the GM's awareness and for agent-only test design (checking agenda `[needs]` tags, or choosing variants to fix in a run). **It is not a plan: never steer play toward any row.** If a row's conditions don't arise, it doesn't happen.

| # | Affordance | Where the fiction allows it | Conditions |
|---|---|---|---|
| 1 | A fight | The camp (an ambush if tells are ignored, or if the party attacks); the guardian at the gate; the guardian inside if the facility is threatened; Si'lot's auto-construct; Ashe and crew; the Inquisitor's mercenaries or Teague at the exit; Si'lot manifested if fought or freed badly; Ilyra's Echo in a Dive | A, B2, E2, Scene 6, choices |
| 2 | A town or court moment | Court: the A2 camp's supper and word traps about old Ilkan's hall; Bastian's and Hollis's court manners. Town: only offstage (the hook giver, the aftermath) | A2 for court; no town scene |
| 3 | Real danger to life | Guardian's Sentinel (B2); lifting the ruptured cell bare-handed and the sickness (C1); the dark water; the workshop's aether leakage; the core shield; a Dive's helpless bodies (E2); Collapse; Si'lot sealing the facility with the party inside; the exit's mercenaries | Various |
| 4 | An aether draw that could trigger a Scorpion | Free draw from the corridor's water (Relic); drawing on the ruptured cell (Relic; spreads sickness); drawing near the core, a prison (Entity); drawing in the Relay Echo (Entity, one Circle higher); passing the core shield (Entity) | C1 for the cell; Dive for the layer |
| 5 | A private scene with an NPC | Hollis by the sick (A2); Bastian away from the fire (A2); Ansel over the debt (A1); Si'lot with the most Gifted PC, or anyone alone in the planning room; Ilyra in the Dive; the Inquisitor or Teague taking one PC aside at the exit; Ashe bargaining alone | Variant-dependent |
| 6 | [needs: town] | None in play. Reroll the agenda, or the run adds a town prologue | — |
| 7 | [needs: town or court] | The A2 camp as a court in exile (a message across the watched camp; Bastian's confidences) | A2 only |
| 8 | [needs: ruin] | Scenes 2 to 5 | Always |
| 9 | [needs: ruin or archive] | The facility; the planning table; the workshop's consoles; the broadcast | Always |
| 10 | [needs: ruin or a place of power] | The core; the relay; the water | Always |
| 11 | [needs: ruin or a grave] | The evacuated facility; Ilyra's Echo (a dead engineer still on shift) | Always; Ilyra only in a Dive |
| 12 | [needs: wilderness or travel] | The approach to the ridge; between camp and gate | Session 1 |
| 13 | [needs: Magi presence] | The hook giver (Magi's request); the Inquisitor (A2); Teague (A1 at Attention 3 with a magic point) | Session 1: hook only. Session 2: A2, or Attention 3 with a magic point |
| 14 | [needs: a stranger] | The camp's people; Si'lot; Ilyra; Ashe; the Inquisitor's party | Always |
| 15 | [needs: a hurt stranger] | The camp's sick (C1); anyone hurt in a fight | C1, or after a fight |
| 16 | [needs: a bargaining partner] | Ansel (A1); Bastian or Hollis (A2); Si'lot; Ashe (E2, only if outgunned); the Inquisitor (only if out-argued) | Variant-dependent |
| 17 | [needs: an aether-bound being or spirit] | Si'lot; Ilyra's Echo | Si'lot always; Ilyra in a Dive |
| 18 | [needs: a place of aether] | The corridor's water; the core; the buried cell (C1) | Always |
| 19 | [needs: a beaten or captured foe] | Only if a fight happens: a scavenger or rebel, a mercenary, Ashe | After row 1 |

19 rows.

---

## 8. Rewards and close

**Every session close:**
- Reconcile rewards for **every** PC, agent PCs included. QV2 left the agent PCs' rewards unpaid.
- List marked Beliefs, Boons and R-REW-3 marks (RUL-29, RUL-30, RUL-40; `marks_report`).
- The user approves their own PC's.
- Log agendas and personas: whether each agenda succeeded and whether it was discovered (GM-only).

**Boons (R-REW-1):** about 2 to 4 per character per session, from marked Beliefs (1 each), Relationship scenes (1) and Discoveries. Likely sources:
- **Session 1:**
  - Beliefs tested by the camp: Kesa's strangers, Garrick's nobody left behind, Halloran's healing as duty, Mirelle's word.
  - The sick (C1).
  - A deal with the camp.
  - The gate.
- **Session 2:**
  - Beliefs tested by the water, Si'lot's offer and the core choice: Tobin's knowledge, Kesa's control, Mirelle's "no power is free", Halloran's promise to the dead.
  - The Magi at the exit.

**Likely marks:**
- **Session 1:** Persuasion and Deceit (contests by RUL-40); Stealth and Awareness; Sensing, Lore or Medicine on the cell; Languages or Lore at the gate; Working (the cure, sensing); Melee if a fight comes.
- **Session 2:**
  - Working (the relay's cells; a difficulty 2 working marks a rating-2 Working).
  - Languages.
  - Lore (difficulty 1 marks only a rating of 1 or less).
  - Rites or Working (the Rite clock).
  - Persuasion against the Inquisitor (her successes are the difficulty).
  - Sensing (the Dive).

**Discoveries** (one per character; relics are rare):
- an Ancillian bracer (rating 1, +1 die to Sensing);
- a protocol (a Circle 1 spell);
- a damaged EM rifle (rating 2, needs repair);
- the planning-table map sketch.

**Influence:**
- Standing with the Magi, the lord or the rebels (A2).
- Favor with the Yisha or Si'lot (Scene 5).
- Favor with a patron for a freely accepted charge (RUL-41).

**Session 1 close:** at the stopping point. Export and verify; record the resume point (§6).

**Campaign end state** (record these at Session 2's close):
- Si'lot's fate.
- The facility: lit, dark or sealed.
- The cell.
- Attention.
- The camp's fate, and the prisoners in A2.
- What the Magi learned, and what the surveyor's report leaves out.
- Standing and Favor changes.
- Relationships gained (RUL-43).
- Each agenda's outcome.

The aftermath hooks are v2 §8, unchanged:
- the Magi's report;
- the Inquisitor, the waking ruin and the detained rebels;
- the Lordling of House Ilkan;
- Si'lot's promise;
- the Ancil and the Path.

## 9. Pacing

- **Keep the GM self-assessment's trims:**
  - cached odds (`ODDS_TABLE.md`);
  - log notes before exporting;
  - prose logs once per session (export and verify at every scene);
  - near-miss costs settled before anything is applied (RUL-42).
- **Agent PCs act on their agendas and Beliefs** at the presence level set in Style. They never decide for the user's PC.
- **Give the user's PC** (when there is one) the decisive moments at the gate, the curator and the core, without taking them from agent PCs whose agendas are live.
