# The Quiet Vault, v2 (GM-only)

> **Reference for v3, not a standalone scenario.** In the tester pack, run `quiet_vault_v3.md`, and read the sections of this file that v3 points to.

> **GM-ONLY. Player agents and the player must not read this file.** It holds secrets, variant tables, foe notes and Scorpion conditions.
> Revised 2026-12-04 for the player-perspective playtest (the agent is GM; the user plays one PC). v1 (`quiet_vault.md`, `quiet_vault.json`) is unchanged and still the source for foe stats.
> Sources: v1; the first playtest's records (kept by the pack author; not in this pack); and the GM's narration in the first playtest's Claude Code transcript (interior, Si'lot, the Inquisitor). Names marked **(seed)** are placeholders added here.

**For:** three to five Tier 1 characters, two or three sessions. **Tone:** wonder with dread. **Engine:** 0.26-playtest, RUL-01 to RUL-37. Six scenes; each exchange three rounds or fewer.

---

## 0. Session init (do this before Scene 1)

1. `session_new` with `campaign: "quiet_vault_v2_player_playtest"` (a sealed choice needs a session file; `session_new` archives the previous session's sealed ledger, so never make the choices first).
2. Make one `sealed_choice` per table below, in order, with the roll_ids given. Equal weights unless the table says otherwise. Each result is written only to `memory/gm_only/` (sealed ledger and `SEALED_ROLLS.md`); the player-readable ROLL_LEDGER shows only "(a sealed choice was made)".
3. `mechanics_export`, then `verify_state`. Report to the player only: "sealed choice <roll_id> exists, verified: yes/no".
4. Read the results with `sealed_inspect` and run the scenario from them. Never reroll, never change a result, never hint at it outside the fiction.
5. Record in `memory/gm_only/TRUTHS.md` which variant rows are live (the "Live?" column), not the reasoning.

| Table | roll_id | Options (pass these exact labels) |
|---|---|---|
| A. Who camps on the ridge | `qv2-init-A-camp` | `A1 desperate villagers`, `A2 court-trained rebels` |
| B. The crack and shell | `qv2-init-B-shell` | `B1 sealed, credentials needed`, `B2 open, guardian awake` |
| C. The leaking buried cell | `qv2-init-C-cell` | `C1 present`, `C2 absent` |
| D. Interior layout (optional, added in v2) | `qv2-init-D-layout` | `D1 as surveyed`, `D2 the old line` |

Table D is optional. Skip it to use D1.

---

## 1. The truth

- The ruin on the Hollow Ridge is an **Ancillian relay facility**, built before the Ancillians fell, evacuated in haste during their war with "the enemy" (most likely the **Ashmedai**, dragons, or their followers). It has a dormant system, a damaged guardian automaton, and a relay console that can open a link into a **digital layer** (the Relay Echo).
- **Si'lot is the splinter.** The Ancillians broke open celestial prisons and freed the Yisha; a splinter of one was captured and **bound into the facility** as its servitor, its "prime functionary". The **black umbrite core** in the Control Chamber is its **sealed cell**: the core's self-generated shielding is the ward, and Si'lot is bound to it and through it to the whole facility. Si'lot calls itself "a sliver". It has outlived its binders and now acts as **curator**.
- **The wards are failing.** The tremors that cracked the hillside were the core's shielding straining. Si'lot is bound but **listening**: it watches every Gifted who enters, and it wants out, or at least to know what became of those who bound it.
- **The seal at the gate** is powered by an aether storage cell housed in the gatehouse's exterior shell. The tremors damaged it (see Table C).
- The relay is one node of the **Ancil**, "the grand network, the prime construct that linked the empire together". The planning table monitors the Layers along a segment of the **Secluded Path**. The last broadcast warns: "Do not open the Path." Other nodes may still be sleeping.
- The party is sent to survey the ruin before anyone else claims it. The question of the adventure is still **what to do with what they find**, and now that includes Si'lot.

### Si'lot and the v1 truths, reconciled

| v1 truth about the splinter | How it shows in v2 |
|---|---|
| Bound | Bound to the facility and its protocols. "I have no choice, that is all." It cannot leave, cannot let "non-inducted" people decide anything within the Ancil, and must seal the facility in an emergency |
| Listening | It watches the two Gifted more than its machines. It sees inside its machines and through every emitter in the facility at once |
| Never lies outright | Everything it says is true as far as it knows. It evades by narrowing ("I don't know where they went"), by protocol ("There is a protocol I must follow"), and by stopping mid-offer |
| Offers a bargain | The bargain it almost offered Kesa ("Perhaps, if you were willing...") is real: a Gifted who accepts induction, or carries a portable vessel, could carry a piece of it out. It envies "my more portable kin" |
| Hunger, Adaptive (foe stats) | Only if it is fought or freed badly. Inside the core it bends the facility to it (+1 die there) |

---

## 2. Variant tables

### Table A. Who camps on the ridge

**A1: desperate villagers (v1).** The **Scavenger crew** led by **Ansel Pike (seed)**, who lost his farm to the tremors and needs salvage to pay a debt. Desperate, not cruel. Respect gets talk and trade. A fight strains Beliefs; a deal earns Standing. Loud violence raises Attention by 1.

**A2: court-trained rebels posing as trappers (as played).** A disciplined band presenting as trappers: alert lookouts on toppled ruins, smokeless hidden fires, spears and slings, a dozen or more in camp. Their **leader** (seed name **Bastian**) is articulate, charismatic and knows the land; he wears a good sword in a well-made sheath. He is **passed-over kin of old Lord Ilkan** (brother, older son or cousin), and the rebels oppose the new **"Lordling" Ilkan**. His confidant, an **old man (seed name Hollis)**, watches hard and tends the sick. Both carry themselves like castle- and court-trained people; the rest are a mix.
- They distrust the Magi ("Servants of the Magi are not welcome in our camp"), stake no claim to the ruin, and want help with their sick (if C1).
- They hide who they are. Subtle questions get stony silence, not lies. Word traps over supper about old Ilkan's hall make the leader refuse to meet the asker's eyes.
- Treason they would admit; banditry they deny.
- **A2 makes the Inquisitor arrive** at the exit (see §5), whatever the Attention.

### Table B. The crack and shell

**B1: sealed, credentials needed (as played).** A ruined gatehouse of stone and a composite that holds its shape. In it, a shell of metal slivers closes the crack like an iris. Before it lies a **bare rectangle of dead ground**, an almost perfect rectangle with no plants where the ruins around are overgrown: the guardian's scan zone. A green light strobes from inside when the shell opens.
- The guardian answers an **Ancillian command phrase** (Mind + Languages, difficulty 2). It stands down but does not deactivate, asks "Please identify yourself. This area is off limits to civilians." It accepts an **archivist** and treats everyone else as civilians.
- To be heard, the speaker must stand **on the dead ground**. A second difficulty-2 Languages test finds the phrase for an archivist and "attendants". Then the iris dilates.
- The guardian then withdraws inside (it went right along the flooded corridor) and does not reappear unless the facility is threatened.

**B2: open, guardian awake (v1).** The shell is jammed open by the tremors and the **damaged guardian** stands at the gate with **Sentinel** active: a free attack on anyone entering or leaving its zone. Run v1 Scene 2: an exchange with a **Disable clock (4)** filled by Mind + Lore, Technology or dead-language command words at difficulty 2; maneuvers and Aid help; heavy attacks fill **Collapse**. The command phrase from B1 also works here and empties the exchange of violence if it lands.

The guardian (both variants): tall, humanoid, a twisted metal frame patched with etched armor that thrums with aether, one bad leg; speaks garbled Ancillian. Stats from v1 (`guardian`).

### Table C. The leaking buried cell

**C1: present (as played).** Three of the camp's people cleared rubble from the gatehouse and pried a **power cell from the seal housing** in the shell. It ruptured. Someone wrapped it in rags and buried it in a shallow, obvious hole a few meters past the far side of the camp. The sick show lightheadedness, vomiting, refusal of food and water, a fever night, a false recovery, confusion, then fever again; red swollen skin and burn-like marks on their hands. The one who tended them first carries a faint aether trace.
- Clues: Soul + Sensing (difficulty 1) says it was something handled; Mind + Lore (Ancillians) names a ruptured aether storage cell (Attention +1); *Aether Sight* shows two disruptions, the gatehouse and the buried cell.
- Lifting it bare-handed: Body + Resolve, difficulty 3. It feels like a hot coal; an iron box does not stop the leak.
- **Repair or return:** Si'lot's workshop can repair it (§3, the workshop), after which it goes back in the **seal in the facility exterior** and the gate works properly again. A Gifted who draws on it instead triggers a **Relic** Scorpion and makes the sickness spread.
- Without the cell the shell cycles erratically ("It was more open before").

**C2: absent.** The cell is still in the seal, cracked by the tremors but not leaking. No sickness in camp. The shell's behavior is Table B's alone. The workshop repair is still available as a maintenance request from Si'lot.

### Table D. Interior layout (optional)

**D1: as surveyed (default).** Section 3, in the order the first playtest found it.

**D2: the old line (v1 zones).** Five zones in a line: Ridge approach, The gate, The cistern hall (flooded pumps and pipes, relic environment), The relay hall (dormant system and protocol console, way into the layer), The vault (the core). Use D1's room descriptions, merged: the planning room is part of the relay hall; the Control Chamber and workshop are the vault.

---

## 3. Interior (D1)

The **opening framing** given to the first party (and usable as is): tremors have cracked open the hillside of the Hollow Ridge; beneath it is an Ancillian relay vault, a station built before the Ancillians fell, with a dormant system, a damaged guardian and a link into a digital layer; at its heart a sealed cell. Keep the last sentence about the splinter out of the player's framing this time.

| # | Room | What is there | Notes |
|---|---|---|---|
| 1 | **The breach** | Past the iris: a little dry ground and rubble, then a **flooded corridor running across** the entry. Something exploded here, long ago or with the tremors | It does not look like a normal way in. The outer iris may close behind the party |
| 2 | **The flooded corridor (cistern)** | Leaking pipes; the water is clear and laced with **clean, ordered aether** ("the good stuff"). Little decay compared with the ruins outside. Right: the guardian's route. Left: lights blink on in sequence toward the relay compartment | A free draw from the water is tempting and **risky** (Relic Scorpion, Circle 1 triggers on a 1). Darkness: Mind + Awareness difficulty 3, 2 with light. At the inner iris, Si'lot's **attendant image** first appears (see §4) |
| 3 | **The relay compartment** | Consoles and unfamiliar mechanical parts snaking in and out. **Two power-cell slots**, both holding empty cells. A second iris onward | Unpowered. Each cell needs charge (a working, difficulty 2 for unfamiliarity). Powering it wakes the console and plays the **evacuation broadcast** through the whole structure (§3.1). Mind + Technology (difficulty 2) opens the second iris. The console accepts a **Dive** into the Relay Echo (v1 Scene 4) |
| 4 | **The planning room** | Wide, dusty, **untrodden** (not even the guardian). A circular table with a lowered, inlaid interior. Consoles on either side; iris doors across and on the far side. Technical symbols on the controls (Mind + Languages, difficulty 1): one "Power on", the rest rotate and zoom | Powered, ceiling emitters throw a **green topographic map** of a large unknown region: a real-time monitor (a few seconds behind) of the **Layers along this segment of the Path**. Si'lot silences the broadcast here and directs the party to the Control Chamber |
| 5 | **The Control Chamber** | A walkway encircling and crossing a **pit about 5 m deep**. Four large machines at equal spacing, each with a console on the walkway; a maze of tubes joins them to a **black floor-to-ceiling cylinder veined with aether circuitry**: the umbrite core, **Si'lot's cell**. A low hum; everyone feels a pressure from it. More iris doors along the walkway | The core is self-shielded. Passing the shield risks "unwelcome effects" (Entity Scorpion, one Circle higher). This is v1's vault (Scene 6) |
| 6 | **The workshop** | Through the left iris: clean tiles, strange machines each with a console. The **repair machine**: a glass container, a handle, a slot sized for the cell; inside, steel tools that look more familiar than their housing | Repair: vice grip, sparking tools, drilling, replacement parts, calipers carry the cell inside. "This is where the real magic happens." **Radiation:** everyone must clear the area while it works. The repair takes as long as the GM needs a downtime scene to take |
| 7 | **Unseen** | The guardian's route to the right; the other planning-room and walkway irises; the seal housing from inside | Not described in play. Invent as needed; see "Missing" |

### 3.1 The broadcast (plays once the relay has power)

A real person's voice, soft behind static, worried and then afraid, speaking to the facility's operators: "--whole facility has been... --until we understand the nature of the enemy. Evacuate to..." A shrill peak. "Do not open the Path. Exit through..." It breaks off and repeats. Translating it: Mind + Languages, difficulty 1. The voice is the operator **Engineer Ilyra (seed)**, whose Echo still works her last shift in the Relay Echo.

---

## 4. Si'lot, the curator (portrayal)

**How it appears:** a **green wire-frame image** of a man in foreign dress, thrown by emitters, with a static-laced voice. It speaks the **lowland tongue**. Low power makes it distort, a thick green scanline resetting it, and loop its last instruction. At full power it materializes beside whoever is working a console, and later hovers by the door.

**Its arc in a visit:**
1. **Attendant.** Loops a maintenance request: "Please proceed to the relay compartment and attend to its maintenance." Treats the party as a repair crew.
2. **Functionary.** Once power returns: "this system is not slated for maintenance", then a list of tasks (repair the cell, return it to the seal, "you may depart").
3. **Curator.** Gives its name when the work is underway: "You may call me Si'lot. I am the prime functionary here, or I was before its evacuation. Now I am something more like a curator."

**RP tips (from how the GM played it):**
- **Courteous, a little dry, quietly lonely.** Apologizes for sounding demeaning ("They are like children in soul"). Admits the map "might be a few seconds behind, honestly".
- **Watches the Gifted**, not its machines. It notices the strain when they reach for aether; skilled humans of old "would barely have noticed".
- **Truthful and narrow.** "I don't know where they left to or why." "I don't know the fate of other servitors." It qualifies rather than lies.
- **Stops itself.** The half-offer, then a long pause: "Perhaps, if you were willing... No. It would not be in your best interest." Pressed, it hides behind protocol: the party are "non-inducted indigenous peoples incapable of having a say within the Ancil".
- **Bound, and says so.** "I have no choice, that is all. I am but a sliver." Learning the fate of those who bound it "might be a possible catharsis". It envies "my more portable kin", while denying it can envy.
- **Protective of the facility.** Offers to "summon the auto-construct" when strangers threaten; "If they threaten the facility, my hand will be forced." Will seal the facility in an emergency and let no outsiders in "unless absolutely necessary".
- **Polite curiosity about the present:** "What are Magi?" It knows nothing after the evacuation.
- **Allows record, not documentation.** A sketch of the map is fine; technical documentation is not.
- **Warm when kindness is shown.** "Thank you. Please be careful."

**What it wants:** to learn what became of the Ancil and its binders; underneath, release. **What it offers:** induction or a portable vessel for a Gifted (the bargain), safe passage, repairs, the map, and its knowledge of the Ancil. **What it will not do:** let non-inducted people decide anything within the Ancil, open the Path, or let the core be harmed without resisting.

---

## 5. Cast

| Opponent | Template | Notes |
|---|---|---|
| Damaged guardian automaton | v1 `guardian` (T1 veteran + Construct) | Table B. Sentinel |
| Scavenger crew | v1 `scavengers` (T1 mook + Thug, group) | Table A1 |
| Rebel band | v1 `scavengers` stats (T1 mook + Thug, group); the leader as a T1 veteran if needed | Table A2. Spears, slings; leader with a sword |
| Rival hedge caster, Corvin Ashe (seed) | v1 `rival`, `rival_crew` | Optional. Use only if neither the Inquisitor nor the veil hunter comes |
| Echo of an engineer (Ilyra, seed) | v1 `echo` | Only if the party Dives |
| Si'lot (the Yisha splinter) | v1 `splinter` (T1 mook + Demon + Thug) | Only if fought, or freed and turned. Uses Coherence in a layer, Health when manifested |
| **The Inquisitor** (seed name **Maren Vosk**; **Ordo Lividus**, LORE-017) | v1 `veil_hunter` template (T2 veteran + Skirmisher + Leader), as a Caster | As played: Mind + Awareness **4 dice**; social contest pool **5** |
| **Her mercenaries** (four) | T1 mook + Thug (group) | Well armed and armored, no uniforms: **Cohors Ferrea out of uniform** (LORE-018) |
| Warden Teague (seed), veil hunter | v1 `veil_hunter` | Only in A1 if Attention reaches 3 and the Inquisitor is not used |

Add mid-session foes with `add_combatant`. Use `contest` for opposed rolls (ties go to the defender).

### The Inquisitor and her mercenaries (late complication)

**When:** at the party's **exit** from the facility (after the seal or core decision), if **Table A2** is live **or** **Attention reaches 3**. In A1 with Attention 3, choose her or Warden Teague; not both.

**Who:** a woman in **black Magi robes** (**Ordo Lividus**, the Inquisition; her mercenaries are **Cohors Ferrea** out of uniform): short hair, opaque **dark red studs** ringing her eyes, brick-colored makeup. Stern, dry, impatient with explanations. She knows the Magi surveyor's name. Her eyes **glow blue** when she reads aether in people.

**What she is doing:**
- **A2:** arresting the rebels for **banditry and treason** on orders from her Order's Master, to return them to the liege lord. She has taken the old man and two others; the leader is not among them.
- **A1:** she has come for the ruin's signature, hunting an unregistered "hedge" working (the party, if they drew loudly) and anyone holding Ancillian salvage.

**What she reveals if out-argued** (contest, Mind + Society or Soul + Persuasion against her pool 5): **Ordo Rutilus** has been making deals with "the peons and their clueless lords", and her Order does "the dirty work of diplomacy". A hedge "only carries so much weight": she will not release prisoners to a non-Magi, but may let the party accompany her.

**Si'lot's reaction:** "What are Magi?"; offers the auto-construct; seals the facility once she threatens it, with or without the party inside.

---

## 6. Scenes (adjusted)

### Scene 1: The ridge
- **Goal (suggested):** learn who is camped there and reach the ruin's entrance without a fight.
- **Challenge:** the camp (Table A), its sick (Table C1). Tells: hidden fires, lookouts on the ruins, tracks. Approach is talk, sneak, trade or ambush.
- **Rules:** R-AMB-1/2, Persuasion, Stealth, Awareness (difficulty 2 by day), Society/History for the lord, Sensing and Lore for the sickness. RUL-27 (no successes fail at any difficulty).
- **Hooks:** A2's grudge against the Lordling and the Magi; Garrick-type characters may remember old Ilkan. Loud violence: Attention +1. Identifying the cell: Attention +1.

### Scene 2: The gate
- **Goal (suggested):** get past the guardian.
- **Challenge:** Table B. B1 is a puzzle of languages and nerve (the dead ground); B2 is v1's Disable-clock exchange.
- **Rules:** exchanges with RUL-28 (no AP outside exchanges), the Disable clock, Collapse, Languages.

### Scene 3: The flooded corridor
- **Goal (suggested):** find a safe way through toward the heart of the structure without losing anyone to the water.
- **Challenge:** dark water, the closing iris, the guardian's trail, the attendant image's loop. The aether-rich water invites a **free draw** (risky; Relic Scorpion; record it with a roll_id).
- **Hooks:** Ancillian blood feels the water answer. Choosing not to draw is a Belief moment.

### Scene 4: The relay
- **Goal (suggested):** power the relay and learn what it holds.
- **Challenge:** the two empty cells (workings at difficulty 2; near misses cost: the broadcast), the console, the second iris, the planning table. Optional **Dive** into the Relay Echo (v1: Fidelity 2, the Law that names have power, Tether clock 4, Ilyra's Echo with the map and the story of the cell).
- **Complication:** if the rival is in play, they reach the sleeping bodies during a Dive.

### Scene 5: The curator
- **Goal (suggested):** learn what this place was, what "the enemy" and "the Path" are, and what the black cylinder is, and make sure the way out is real.
- **Challenge:** a downtime scene on the walkway while the workshop repairs the cell (C1) or does Si'lot's maintenance (C2). Si'lot talks (§4). Lore (Ancillians) at difficulty 1 explains the Ashmedai and the Secluded Path.
- **The bargain:** Si'lot's half-offer to the most Gifted PC. Pressing it is a Belief test.

### Scene 6: The core and the seal
- **Goal (suggested):** decide what to do about Si'lot and its failing cell, return the repaired cell to the seal (C1), and get out.

| Choice | Consequences |
|---|---|
| Free it | The bargain: a Gifted is inducted or carries a portable vessel. Otherworldly influence (Favor 1 with the Yisha), with obligations. Attention +2. The facility goes dark; the guardian stops. It may betray them later, never with an outright lie |
| Destroy it | A Grand-scale ritual against the core: a **Rite clock**, Entity Scorpions one Circle higher. Si'lot resists with the facility (+1 die there). Success removes a threat, kills the facility and earns Standing with the Magi |
| Reseal it | Restore the core's shielding: a **Rite clock of 4**, with Si'lot's help. It stays curator, grateful; the problem waits. Si'lot will think on a way for the party to be heard at the seal |
| Promise and leave | Return the cell, promise to seek the fate of its binders, take the sketch and leave. The wards fail within a season unless someone returns. The seal closes; re-entry "might be difficult" |

- **Exit complication:** the Inquisitor (§5) if A2 or Attention 3+; otherwise the rival or nothing.

---

## 7. Rewards

- **Boons:** about 2 to 4 per session, with Beliefs and Relationships touched.
- **Discoveries (one per character; relics are rare):** an **Ancillian bracer** (rating 1 relic, +1 die to Sensing); a **protocol** (a Circle 1 spell for a caster); a **damaged EM rifle** (rating 2, needs repair); a **sketch of the planning-table map** (a Discovery about the Path, not a relic).
- **Influence:** Standing with the Magi or with the local lord; Standing with the rebels (A2); Favor with the Yisha or with Si'lot, depending on Scene 6.
- **Marks:** per R-REW-3 and RUL-29 (a near miss turned into success marks a Failure).
- **Advancement:** `advance` persists under campaign `quiet_vault_v2_player_playtest` only.

## 8. Aftermath and hooks

- **The Magi:** they will want a report and will notice the ruin's signature. What does the surveyor leave out?
- **The Inquisitor and Ordo Rutilus:** the road to the liege lord; the prisoners; deals between the Orders and the lords.
- **The Lordling Ilkan (A2):** who was passed over, and why.
- **Si'lot:** the promise to learn what became of its binders; the half-offer; the failing wards.
- **The Ancil and the Path:** the map, the broadcast's warning, other sleeping nodes, the Ashmedai.

## 9. Missing from the sources

- **GM-authored alternative layouts:** none were given in play. Table D (the old line) is drawn from v1, not from the GM.
- **The unseen rooms** (§3 room 7): not described in play.
- **Names:** the rebel leader, the old man and the Inquisitor were unnamed in play; the seed names here are placeholders.
- **Inquisitor and mercenary stat blocks:** only her two pools were given in play; the rest uses v1 templates.

## 10. Pacing

- Keep exchanges to three rounds or fewer; move a scene along once it stops serving its purpose.
- Let the place show what power costs: the easy draw in the water and Si'lot's bargain should both feel tempting.
- The player chose one PC; the GM runs the others. Give the player's PC the decisive moments in Scenes 2, 5 and 6.
