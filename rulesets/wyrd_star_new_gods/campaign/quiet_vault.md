# The Quiet Vault (GM-only)

> **Reference for v3, not a standalone scenario.** In the tester pack, run `quiet_vault_v3.md`, and read the sections of this file that v3 points to.

> **GM-ONLY. Player agents must not read this file.** It contains secrets, foe stats, and Scorpion die conditions.
> Source: *Wyrd Star Sample Adventure: The Quiet Vault, Draft 1* (rules reference v0.25). Machine-readable version: `quiet_vault.json`.
> NPC names and a few small details marked **(seed)** were added to make the cast playable. They are placeholders.

**For:** three to five Tier 1 characters, over two or three sessions. **Tone:** wonder with dread. **Length:** six scenes, each exchange three rounds or fewer.
**One-shot version:** run Scenes 2, 4, and 6. **Scaling up:** make the guardian a Tier 2 automaton and add a veil hunter from the start. **Scaling down:** remove the rival, and let the splinter be the only threat.

## The truth (what is actually going on)

- The ruin is an **Ancillian relay vault**, a station from before the Ancillians fell. It has a dormant system, a damaged guardian automaton, and a link into a **digital layer**.
- At its heart is a **sealed cell**. The Ancillians once broke open celestial prisons and freed the Yisha, and this cell holds a **splinter** they captured and bound. The wards are failing. The splinter is bound but **listening**.
- The relay is one node of an Ancillian network. Others may still be sleeping.
- The tremors that cracked the hillside were the wards straining.
- The party is sent to survey the ruin before anyone else claims it. The question of the adventure is **what to do with what they find**.

## Hooks (choose one, or let the party choose)

| Hook | What sends them |
|---|---|
| The Magi's request | A stretched Magi journeyman asks the party to survey the ruin and report. The Magi are watching the veil and cannot spare a master |
| The lord's need | The tremors cracked the town's cistern, and the local lord wants the ruin sealed, or tapped for water and power |
| The cult's rumor | A cult of one of the New Gods wants whatever sleeps there. The party may belong to it, spy on it, or race it |

Tie each character's Beliefs and Relationships to the ruin: a teacher who vanished nearby, a faction owed a favor, a Belief about locked-away knowledge. See each pregen's `hook` field.

## The ruin (five zones in a line; distances are not counted)

| Zone | What it is | Notes |
|---|---|---|
| Ridge approach | A scrubby slope above the cracked hillside | Where the scavengers camp |
| The gate | A collapsed gatehouse of composite and stone | A damaged guardian automaton still watches it |
| The cistern hall | A flooded hall of old pumps and pipes | Nanite-rich water, and an unstable **relic** environment |
| The relay hall | A dormant system with a protocol console | The way into the digital layer |
| The vault | A warded cell at the heart of the ruin | The sealed Yisha splinter and the Ancillian cache |

**Clocks:** **Collapse** (4): fills when heavy attacks or big draws shake the ruin. A full clock closes the way back. **Attention** (optional, 0 to 6): loud magic and a discovered dark draw raise it; at 3 a veil hunter arrives.

## The cast

| Opponent | Template | Pool | Def | Health | AP | Ability |
|---|---|---|---|---|---|---|
| Damaged guardian automaton | T1 veteran + Construct | 4 | 3 | 10 | 2 | **Sentinel:** free attack on anyone entering or leaving its zone |
| Scavenger crew | T1 mook + Thug (group) | 4 | 1 | 4 | 3 | Acts as one unit |
| Rival hedge caster | T1 veteran + Caster | 4 | 2 | 4 | 3 | **Charged rod:** a level 2 spell, reserve 3 |
| Echo of an engineer | T1 mook + Ghost | 4 | 1 | 3 | 3 | **Memory drain**; uses Coherence |
| Yisha splinter | T1 mook + Demon + Thug | 5 | 1 | 4 | 3 | **Hunger. Adaptive** |
| Veil hunter (optional) | T2 veteran + Skirmisher + Leader | 6 | 3 | 6 | 4 | **Command** |

The Yisha splinter uses Coherence in a layer and Health when manifested. It bends to its environment, gaining +1 die there, and the GM can turn one of the environment's Laws against it.

**NPC seeds (placeholders):**
- **Ansel Pike (seed):** leader of the scavengers, a desperate villager who lost his farm to the tremors. Wants the salvage to pay a debt. Will talk if shown respect, and will trade.
- **Corvin Ashe (seed):** the rival hedge caster. Freelance, sells to the highest bidder, calm and polite. Wants the cache. Will bargain if outgunned.
- **The Echo (seed name: Engineer Ilyra):** repeats her last shift. Can be spoken to. Holds a map of the vault and the story of the cell. Dignified, tired, a little afraid.
- **The Splinter:** patient, curious, courteous in a way that feels like a hook. Never lies outright. Offers a bargain.
- **The veil hunter (seed name: Warden Teague):** a Magi enforcer, weary, by the book.

## Scenes

### Scene 1: The ridge
- **Goal (players decide, suggested):** reach the ruin's entrance.
- **Challenge:** a scavenger crew has camped on the ridge. The party can talk, sneak, trade, or ambush them. If they ignore the tells (smoke, tracks, a lookout), the scavengers may ambush them.
- **Rules tested:** R-AMB-1, R-AMB-2, Persuasion and Stealth checks, Surveying, R-ROLL-5.
- **Hooks:** the scavengers are **desperate villagers**. A fight strains a Belief or a Relationship, and a deal earns Standing. Loud violence raises Attention by 1.
- **Foes:** `scavengers`.

### Scene 2: The gate
- **Goal (suggested):** get past the guardian.
- **Challenge:** the guardian's **Sentinel** ability controls its zone. The party can fight it, disable it, or lure it.
- **Rules tested:** an exchange with a **Disable** clock (4). Mind + Lore, Technology, or dead-language command words at difficulty 2 fill it. Maneuvers (Pinned, Off-balance) and Aid help. **Heavy attacks fill the Collapse clock.** R-SCENE-5 (aim for three rounds), R-EXCH-2, R-AP-1, R-MAN-1.
- **Note:** a straight fight is slow (the baseline fight simulation found that Defense 3 makes hits rare). The clock is the intended route.
- **Foes:** `guardian`.

### Scene 3: The cistern hall
- **Goal (suggested):** cross the flooded hall to the relay hall.
- **Challenge:** the water is thick with nanites. A door needs power, and the easy source is a **free draw** from the environment.
- **Rules tested:** Surveying (Mind + Sensing, difficulty 2) reveals stressed ground. A free draw is **risky**, and the Scorpion die applies. R-AE-10, R-SCORP-1 to R-SCORP-6, R-AE-2 (Spent), R-AE-8 (committing).
- **Scorpion table:** **Relic** (an unstable relic environment). Circle 1 triggers on a 1. Fitting results: Tier 1 **Responsive** (the door hums), Tier 2 **Quirk** (it replays an old voice), Tier 3 **Fault** (it leaks aether and reroutes the draw). Set `pushed` if a caster draws beyond a comfortable limit.
- **Hooks:** a character with **Ancillian blood** feels the water answering them, which is a tell.
- **Foes:** none. The environment is the opponent.

### Scene 4: The relay
- **Goal (suggested):** learn what the relay holds.
- **Challenge:** the dormant system accepts a **Dive** (Soul + Sensing). The party enters a layer as **projected**: their bodies are helpless, and a **Tether** clock of 4 tracks the link.
- **The layer:** the **Relay Echo**, **Fidelity 2** (Shifting), with the **Law that names have power** (+2 dice against what a name names). No administrator. The Echo of an Ancillian engineer repeats her last shift. She can be spoken to, and she holds a **map of the vault** and **the story of the cell**.
- **Rules tested:** R-DIG-1 to R-DIG-6. Drawing is easier and more dangerous in the layer (difficulty -1, Entity scorpion one Circle higher, default Entity table, tier +1). Memory drain strains the Self. Harm marks the Self, and a full Self track forces a projected character out with a Scar.
- **Complication:** the rival may attack the sleeping bodies (Scene 5), and a **rooting** roll (Soul + Sensing, difficulty 3) can save a consciousness.
- **Foes:** `echo`.

### Scene 5: The rival
- **Goal (suggested):** deal with the rival hedge caster and their crew.
- **Challenge:** the rival is after the cache. If the party **scouted**, they can ambush the rival at the relay hall door. If not, the rival ambushes their **bodies during the Dive**.
- **Rules tested:** R-AMB-1 and R-AMB-2 in either direction, Conditions from maneuvers, Aid, a bargain with the rival (Persuasion, Influence), Spent and reserve.
- **Optional:** a **veil hunter** arrives if Attention reaches 3.
- **Foes:** `rival`, `rival_crew`, optionally `veil_hunter`.

### Scene 6: The vault
- **Goal (suggested):** decide what to do with the sealed cell.
- **Challenge:** the cell's wards are failing. The splinter is bound but listening. The party can free it, destroy it, reseal it, or leave it and take the cache.

| Choice | Consequences (proposed) |
|---|---|
| Free it | A bargain with the splinter: Otherworldly influence (Favor 1), with obligations. Attention +2. It may betray them later |
| Destroy it | A Grand-scale ritual under pressure: a **Rite clock**, with Entity scorpions. Success removes a threat and earns Standing with the Magi |
| Reseal it | Restore the wards: a **Rite clock of 4**. It leaves the problem for later, and a rival may return |
| Take the cache and leave | The cache is secure, but the wards fail within a season. The consequences land in a later story |

- **Rules tested:** Rite clocks (Soul + Rites), R-SCORP (Entity), R-PAT-1 to R-PAT-5, Standing, Attention, and the player's choice under pressure.
- **Foes:** `splinter`.

## Rewards

- **Boons:** about 2 to 4 for the session, with Beliefs and Relationships touched.
- **Discoveries (choose one per character; relics are rare):** an **Ancillian bracer** (a rating 1 relic, +1 die to Sensing), a **protocol** (a Circle 1 spell for a caster), or a **damaged EM rifle** (a rating 2 relic, which needs repair and is a story hook).
- **Influence:** Standing with the Magi or the local lord, or Favor with the Yisha, depending on the choices.
- **Marks:** traits used in challenging tests, as usual.

## Aftermath and hooks

- **The Magi:** they will want a report, and they will notice the ruin's signature.
- **The rival:** if they escaped, they may return with allies.
- **The splinter:** whatever the party did with it, it is part of a larger story of the Yisha.
- **The wider network:** the relay is one node of an Ancillian network. Others may still be sleeping.

## Pacing notes for the GM

- Keep each exchange to three rounds or fewer. If a scene stops serving its purpose, move it along.
- Let the ruin show what power costs. The easy draw in the cistern hall, and the bargain in the vault, should both feel tempting.
