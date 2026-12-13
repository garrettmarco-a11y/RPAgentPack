# Wyrd Star Rules, Agent Edition

**Scope:** the Wyrd Star Magic System, Era of the New Gods module, Tier 1 play (Rules Draft v0.25, Quick Start playtest draft 1).
**Purpose:** a precise, citeable statement of the rules for AI agents. Each rule has an ID (R-...) so agents and humans can point to it in logs and issue reports.
**Authority:** this file sits below `CORE_RULES.md` and `ACTIVE_CAMPAIGN.md`. The rules engine (`engine/`) is the authority for dice and arithmetic. Where this file is ambiguous, an **approved** ruling in `RULINGS.md` is an authorized fallback (CORE §8.3). If neither covers the situation and the ruling could materially affect the outcome, **ask the user**. If the stakes are low, make a clearly reversible assumption, keep playing, and log it as a `RULING-NEW` note.

Words in **bold** are game terms. "GM" is the game master. Numbers are final unless marked *(proposed)*.

---

## 1. The core roll

- **R-ROLL-1 Pool.** A pool is an Attribute plus an Ability (Body, Mind, or Soul, plus a rated Ability), in d10s. Any Attribute can pair with any Ability when the fiction supports it.
- **R-ROLL-2 Success.** Each die showing 8, 9, or 10 is a success. Every pair of 10s adds one bonus success (three 10s = one bonus).
- **R-ROLL-3 Chance die.** If the pool is 0 or less, roll one die. It succeeds only on a 10 (no bonus).
- **R-ROLL-4 Difficulty.** The number of successes needed: 1 Routine, 2 Standard, 3 Hard, 4 Extreme, 5 Heroic.
- **R-ROLL-5 Margin.** Margin = successes minus difficulty.
  - +1 or more: **clean success**. Each extra success buys an **Edge**.
  - 0: **success with a complication**.
  - -1: **near miss**. Fail, or succeed at a cost agreed with the GM.
  - -2 or worse: **failure with a consequence**.
- **R-ROLL-6 Snag.** If the dice show more 1s than successes, the roll has a Snag. It adds a complication to the result, even a clean success. On a failure it makes the consequence harsher.
- **R-ROLL-7 Aid.** An ally who spends a Minor action gives +1 die on your next roll, up to +3 in total.
- **R-ROLL-8 Position.** Having Position lowers the difficulty by 1. An opponent having it raises the difficulty by 1. Minimum difficulty 1.
- **R-ROLL-9 Specialty.** A narrow area within an Ability adds +1 die when it clearly applies. Every character has one free specialty.
- **R-ROLL-10 Relationship dice.** Once per scene, acting for or with a Relationship adds +1 (Minor), +2 (Major), or +3 (Defining) dice.
- **R-ROLL-11 Willpower.** Spend 1 Willpower for +2 dice before a roll, to ignore wound penalties for a round, or to reduce a complication by one tier.
- **R-ROLL-12 Edges.** Typical Edges for an attack: +1 harm, push or disarm, gain Position, ignore 1 armor. For other rolls: extra effect, speed, or information.

**Odds (chance of at least the successes needed):**

| Diff | Pool 4 | Pool 5 | Pool 6 | Pool 7 |
|---|---|---|---|---|
| 1 | 76% | 83% | 88% | 92% |
| 2 | 35% | 47% | 58% | 67% |
| 3 | 11% | 20% | 29% | 39% |
| 4 | 3% | 7% | 12% | 19% |

Use the `odds` tool for any other pool. A typical starting pool is 4 to 7 dice.

## 2. Characters

- **R-CHAR-1 Attributes.** Body, Mind, Soul, rated 1 to 5. Creation: each starts at 1, add 5 points, maximum 4.
- **R-CHAR-2 Abilities.** Rated 0 to 5. Creation: 12 points, maximum 3. Groups:
  Physical (Athletics, Brawl, Melee, Ranged, Stealth, Survival, Pilot, Larceny);
  Knowledge (Craft, Investigation, Lore, Medicine, Technology, Awareness, Languages, Society);
  Social and Spirit (Command, Deceit, Empathy, Persuasion, Resolve, Intuition, Performance);
  Aether (Working, Spellcraft, Rites, Sensing, Transmutation).
- **R-CHAR-3 Defense.** 1 + half your best of Athletics, Brawl, or Melee, rounded down. It is the difficulty to hit you.
- **R-CHAR-4 Health.** Body + 5 boxes.
- **R-CHAR-5 Willpower.** A pool of Soul + Resolve points.
- **R-CHAR-6 Action points.** 4 per round, or 5 if Body or Mind is 4 or higher.
- **R-CHAR-7 Aether stats.** **Reserve** (points that pay for effects), **Capacity** (0 to 5; sets reserve and the highest Circle: Circle 1 needs Capacity 1, Circle 2 needs 3, Circle 3 needs 5), **Access** (0 to 5; the number of spells known and instruments usable), and a **Draw attribute** (Body, Mind, or Soul, by tradition).
- **R-CHAR-8 Beliefs.** Three short statements. When you act on one at a cost, mark it. Each marked Belief earns 1 Boon at the end of a session.
- **R-CHAR-9 Relationships.** Three ties. Minor, Major, or Defining. One may be **negative** (-1 to -3): once per session the GM may bring it into a scene as a complication, and the player gains 1 Boon if they accept it (or spends a Willpower point to refuse).
- **R-CHAR-10 Willpower regained.** 1 for rest or relaxation. 1 for a scene where a Belief is reinforced. A full reset at the end of a story *(proposed)*.

## 3. Scenes

- **R-SCENE-1 Goal.** The **players set the scene's goal**. The GM has the final say on changing or ending the scene.
- **R-SCENE-2 Rolling.** Roll only when failure would change the story and the outcome is uncertain. Otherwise narrate success.
- **R-SCENE-3 Fail forward.** A failure changes the situation. Never answer a failed roll with nothing happening.
- **R-SCENE-4 Exchange.** When several characters act against each other under pressure, play it as an exchange in rounds.
- **R-SCENE-5 Three rounds.** An exchange should last three rounds or fewer. At the end of each round the GM asks whether the scene still serves its purpose. At round three, wrap up with diceless actions (the players describe how the goal is met and what it costs) or with one high-risk roll (failure has a harsh consequence, success completes the goal).
- **R-SCENE-6 Clocks.** A goal can be a clock of 3 to 8 segments. Clean success fills 1 plus 1 per Edge. Success with a complication fills 1 and adds a complication. Near miss fills 1 at a cost. Failure fills 0 and has a consequence.

## 4. Exchanges

### Setup and initiative
- **R-EXCH-1 Zones.** Close (arm's reach), Near (a few steps), Far (across a room or street), Away (out of the exchange). Distances are not counted.
- **R-EXCH-2 Initiative.** Each character rolls Mind + Awareness. Most successes acts first. Ties: higher Body, then players before opponents. A **Surprised** character acts last in round one.
- **R-EXCH-3 Momentum.** After each round, a character who scored a clean success moves up one place. A character who took harm, or suffered a failure with a consequence, moves down one.

### Action points
- **R-AP-1 Costs.** **Quick** 1 AP (speak, draw or stow an item, shift within a zone, take cover, brace). **Minor** 2 AP (move one zone, Aid, a level 1-2 spell, a Light attack, a small maneuver). **Major** 3 AP (a Standard attack, a level 3 spell, a complex maneuver, sprint two zones). A Heavy attack is a Major plus 1 AP (4 AP).
- **R-AP-2 Brace.** A Quick action: +1 difficulty to hit you until your next turn.
- **R-AP-3 Holding AP.** You may keep 1 AP to take a Quick action out of turn. Other unused AP are lost at the end of the round.

### Attacks and harm
- **R-ATK-1 Attack roll.** Roll Attribute + Ability against the target's Defense as the difficulty. Defense is modified by: shield (+1 or +2), brace (+1), each earlier attack on the same target this round (+1 each), Off-balance (-1, min 1), Surprised (-1), Exposed (-1), and Position (+/-1).
- **R-ATK-2 Harm.** On a hit, harm = the weapon's base + extra successes (on a clean success). A success with a complication hits for the base only. A near miss is the GM's call (see R-ROLL-5). A failure is a miss with a consequence.
- **R-ATK-3 Weapons.** unarmed 1 Bruise (Light) / knife 1 Wound (Light) / sword, axe, mace 2 Wound (Standard) / spear 2 Wound (Standard, Reach) / great weapon 3 Wound (Heavy) / bow 2 Wound (Standard, Near and Far, Ammo) / crossbow 2 Wound (Standard, Piercing 1, Reload). Light = Minor action, Standard = Major, Heavy = Major plus 1 AP.
- **R-ATK-4 Armor.** Armor has a rating (padded 1, mail 2 and Bulky, plate 3 Bulky and Noisy). In each hit that many boxes are reduced by one kind: Severe to Wound, Wound to Bruise, Bruise to nothing. **Piercing X** lowers armor by X for the attack.
- **R-ATK-5 Shields.** A shield adds its rating to the difficulty to hit you (buckler +1 melee, shield +1, tower shield +2 and Bulky).
- **R-HARM-1 Kinds.** **Bruise** heals 1 box per hour of rest. **Wound** heals 1 box per day. **Severe** needs treatment (Mind + Medicine, difficulty 3, 1 box per week).
- **R-HARM-2 Track.** Each box holds one kind of harm. When the track is full, new harm upgrades existing marks (Bruise to Wound, Wound to Severe).
- **R-HARM-3 Penalties.** With 3 or fewer boxes unmarked: -1 die to all pools. With 2 or fewer: -2. With 1: -3.
- **R-HARM-4 Out and Dying.** When every box is marked you are out of the fight. If every box is a Wound or Severe harm, you are **Dying**: you die after Body + Resolve minutes unless stabilized (Mind + Medicine, difficulty 3) or healed by an effect. If any box is a Bruise you are unconscious or beaten, but not Dying.
- **R-HARM-5 Groups.** Mook groups act as one unit with one shared Health track and the stats of one mook.

### Maneuvers, Conditions, ambushes
- **R-MAN-1 Maneuver.** Any action that changes the situation without directly harming: trip, grapple, disarm, shove, feint, create an opening, hide, take a position. Roll the fitting Attribute + Ability against the target's Defense (or a difficulty the GM sets). A simple maneuver is a Minor action, a complex one is Major. A clean success gains Position or imposes a Condition.
- **R-MAN-2 Conditions.**

| Condition | Effect | Ends |
|---|---|---|
| Pinned | Cannot leave its zone | Break free: Minor action, difficulty 2 |
| Off-balance | -1 Defense (min 1) | End of its next turn |
| Disarmed | Drops a weapon or item | Picked up as a Quick action |
| Shaken | -1 die to all pools | End of scene, or a Willpower point |
| Blinded | -1 die, no ranged attacks | Cleared as a Minor action, or end of scene |
| Exposed | Attacks against it: difficulty -1 | End of its next turn |
| Spent | -1 die to all pools | A reserve point is regained |

- **R-AMB-1 Launching an ambush.** Needs cover, time, or a distraction. Roll Body + Stealth against the highest Awareness among the targets (or a difficulty the GM sets). One ambusher leads, the others Aid. Clean success: full surprise. Targets are **Surprised** (act last, hold no AP, -1 Defense until they act) and the first attack gets +2 dice. Success with a complication: surprise, but something gives you away or the targets scatter. Near miss: choose no surprise but keep Position, or surprise at a cost. Failure: you are spotted, lose Position, and the targets act first with Position.
- **R-AMB-2 Being ambushed.** A character with a reason to suspect trouble (a tell, scouting ahead, an ally with Sensing) rolls Mind + Awareness against the ambushers' result before the exchange. A clean success spots it and can warn others as a Quick action. A last-moment reaction (Hard, 3, Mind + Awareness) removes the -1 Defense but the character still acts last.

## 5. Aether

- **R-AE-1 Reserve.** Reserve points pay for effects. A night's rest refills it. A calm scene restores 1 point per Capacity dot.
- **R-AE-2 Spent.** When your uncommitted reserve reaches 0 you are **Spent**: -1 die to all pools until you regain a point.
- **R-AE-3 Spells.** Pre-recorded protocols. You know spells up to your Access. A spell costs reserve equal to its level. Roll **Mind + Spellcraft** (Nudge uses Soul + Spellcraft). Difficulty is one lower than a working of the same level, minimum 1. Every Circle 1 spell is difficulty 1.
- **R-AE-4 Workings.** Improvised effects. A working costs level + 1 reserve. Roll **Soul + Working**. Difficulty by level: 1-2 is 1, 3-4 is 2, 5-6 is 3.
- **R-AE-5 Casting time.** Levels 1-2 are Minor actions. Levels 3 and up are Major.
- **R-AE-6 Circles.** Circle 1 = levels 1-3, Circle 2 = 4-6, Circle 3 = 7-9. Circle 4 (Epic) is outside player reach and breaks the veil almost automatically: treat as a story event.
- **R-AE-7 Aether attacks.** Harm boxes equal the effect's difficulty (spells list their own). Energy effects below level 3 mark Wounds. Energy at level 3 or higher marks Severe harm. See RULINGS for the roll and armor interaction.
- **R-AE-8 Committing.** Effects last for a scene. To keep one longer, or to sustain a ward, aura, or bound spirit, commit reserve: 1 point per 2 levels (at least 1), in addition to the casting cost. Committed points cannot be spent or refilled while the effect lasts. At most half your reserve. The effect ends if you are knocked out or Dying.
- **R-AE-9 Instruments.** A wand or staff that holds a protocol runs it once per scene without spending reserve.
- **R-AE-10 Draw.** To get more aether than your reserve holds, make a free draw: roll Draw attribute + Transmutation. Size 1 / 2 / 3 supplies 2 / 4 / 6 points at difficulty 1 / 2 / 3. Free draws are risky. (Converting other energy into aether, Transmutation 3 and up, is not covered at Tier 1.)

**Starter spells (all Circle 1):**

| Spell | Lv | AP | Effect |
|---|---|---|---|
| Spark | 1 | Minor | Heat flare at Near range. Marks 1 Wound, plus extra successes |
| Mend | 1 | Minor | Heals 1 Bruise or Wound in your zone |
| Aether Sight | 1 | Minor | See aether signatures until end of scene: +1 die to Sensing and Surveying |
| Nudge | 1 | Minor | Push at Near range. Imposes Pinned, Off-balance, or Disarmed (Soul + Spellcraft) |
| Hush | 1 | Minor | Mutes sound in your zone: allies there +1 die to Stealth |
| Kinetic Ward | 2 | Minor | An ally in your zone gains +1 Defense until end of scene or until broken (Hard test or 3 harm) |
| Flare | 2 | Minor | Every target in one Near zone takes 1 Bruise and may be Blinded |
| Bind | 2 | Minor | Pins a target in its zone until it breaks free |
| Read the Static | 2 | Minor | Ask a dormant system one question; the GM answers truthfully if it knows |
| Lightning Lash | 3 | Major | Arc at Near or Far range. Marks 2 Severe harm |
| Greater Mend | 3 | Major | Heals 3 boxes of harm on one target, or stabilizes a Dying character |
| Short Step | 3 | Major | You and one willing ally move up to two zones, ignoring Pinned |

### The Scorpion die (GM-only)
- **R-SCORP-1 When.** The GM rolls a hidden d10 whenever a draw is risky: a free draw from the environment, a push beyond a comfortable limit, a stressed place (saturated, depleted, a tomb, a prison, a watched site), or a faulty instrument. A stored draw from a sound instrument, or spending your own reserve, is not risky.
- **R-SCORP-2 Trigger.** It triggers on a 1 (Circle 1 effects), 1-2 (Circle 2), or 1-3 (Circle 3). Epic effects always trigger. Skill does not change the chance.
- **R-SCORP-3 Tier.** Tier = the effect's Circle, +1 if the main roll failed, +1 if the caster pushed, -1 for a Willpower point spent, -1 if the caster's Working is 3 or more. Never below 1 or above 5.
- **R-SCORP-4 Table.** The place picks the table: Physical (saturated or depleted ground), Entity (near a digital layer, a prison, a watched or haunted site), Relic (near a tomb, a ruin, old hardware). The tables are in `engine/wyrdstar/data/rules_tables.json` and are returned by the `scorpion` and `draw` tools.
- **R-SCORP-5 Sealed roll.** The Scorpion die is hidden from the **characters**, never from the user. Players know which conditions make a draw risky, but characters do not learn whether it triggered until the reveal point. The engine generates the roll once, records it at once in the sealed ledger (user-readable), and never alters or rerolls it. Deliver a triggered result through the fiction and the tells. If it did not trigger, say nothing in the fiction.
- **R-SCORP-6 Tells.** Body (automatic on any trigger). Aether Sense (Soul + Sensing at difficulty = tier; clean success lets the character flinch and lower the tier by 1 as a Quick action or Willpower). Instrument (warms, hums, flickers; marks Relic or Entity). Companion (ally rolls vs the tier). Surveying (Mind + Sensing, difficulty 2, before drawing; reveals stressed ground). Delayed fuse (Entity results may arrive hours or days later).

## 6. The digital layer (Tier 1 subset)

- **R-DIG-1 Diving in.** Roll Soul + Sensing at difficulty = the layer's Fidelity. You enter **projected**: your consciousness is in the layer, your body stays behind, helpless.
- **R-DIG-2 Tether.** A clock of 4 tracks the link to your body. It fills when you take Wound or Severe harm in the layer, when your body is disturbed, or when the GM calls for it. A full Tether cuts you off.
- **R-DIG-3 Rooting.** If your body is attacked or destroyed, your consciousness evaporates unless you root yourself in the digital in time: Soul + Sensing, difficulty 3, Major action.
- **R-DIG-4 Avatar and Self.** Attributes and Abilities carry over, but the layer's Laws decide how they apply. Your Health track becomes your **Self**: Bruises are disorientation, Wounds are fraying (memory, skill, senses), Severe is corruption. A full Self track forces you out with a Scar.
- **R-DIG-5 Drawing in a layer.** Difficulty is 1 lower (minimum 1), every draw is risky (including from your own reserve), the Scorpion die uses the Circle one higher, Entity is the default table, and Entity results are one tier higher.
- **R-DIG-6 Engine mapping.** Create a clock named `tether` (size 4). Track the Self with the `apply_harm` tool on the character. The layer's Laws (for example "names have power: +2 dice against what a name names") are the GM's to apply with `extra_dice`.

## 7. Patrons

- **R-PAT-1 Favor and Debt.** Favor (1 to 5) is standing with a patron and sets how many gifts you hold. Debt (0 to 4) is what you owe. The cleric and warlock pregens start at Favor 1 with one gift.
- **R-PAT-2 Invoking.** Once per scene, as a Quick action: +2 dice on a roll tied to the patron's domain, or reduce a complication by one tier, or regain 2 reserve points. Invoking adds 1 Debt.
- **R-PAT-3 Demands.** At Debt 3 the patron makes a Demand, a task or scene the GM frames. Serving it clears the Debt. Ignoring it costs 1 Favor and your gifts for the rest of the session.
- **R-PAT-4 Taboos.** Each patron has one or two. Breaking one adds 2 Debt and lowers Favor by 1.
- **R-PAT-5 Tenet and pact-link.** A cleric's Tenet is one of their Beliefs. A warlock's pact-link is an instrument: draws through it are stored draws and are not risky, but if the link is damaged, removed, or contested the patron's attention triggers an Entity scorpion.

## 8. Rewards and growth

- **R-REW-1 Boons.** From marked Beliefs (1 each), Relationship scenes (1), and Discoveries. Plan on about 2 to 4 per session.
- **R-REW-2 Spending.** Between sessions: a new spell costs Boons equal to its level (needs a source, Access for another spell, and Spellcraft at least half its level); a talent costs 1 to 3; a specialty 1.
- **R-REW-3 Marks.** When you roll an Ability in a challenging test (difficulty at least equal to its rating), mark a Success or a Failure. An Ability rises to the next rating when it has marks equal to the new rating, including at least one Failure.
- **R-REW-4 Attention (optional).** A track from 0 to 6 per region. +1 for a tier 2 or higher Entity scorpion, a Circle 3 working, or open lawbreaking. -1 for a week of quiet. At 3 an authority investigates, at 5 it intervenes, at 6 a power responds with force.

## 9. Building foes

Base stats by template (engine data: `tier_base`):

| Template | Pool | Defense | Health | AP |
|---|---|---|---|---|
| T1 mook | 3 | 1 | 3 | 3 |
| T1 veteran | 4 | 2 | 6 | 3 |
| T2 veteran | 6 | 2 | 7 | 3 |
| T3 master | 7 | 4 | 9 | 5 |
| T3 boss | 9 | 5 | 11 | 6 |
| T4 | 10 | 6 | 20 | 8 |

Roles add: Thug (pool +1, Health +1), Soldier (Defense +1, Health +1), Skirmisher (Defense +1, Health -1), Caster (Health -2, reserve 3 x tier), Leader (AP +1), Ambusher (pool +1, Health -1), Brute (Health +3, Defense -1, AP -1, +1 harm). Types: Construct (Defense +1, Health +4, AP -1), Ghost (pool +1), Demon (pool +1). Magical: pool +1, reserve 3 x tier. Large: Health +3, harm +1, Defense -1. Huge: Health +6, harm +2, Defense -2.

- **R-FOE-1 Groups.** Mook groups: one unit with one track. Veteran groups: -1 in each column, one shared track. Master groups: +1 in each column, each keeps its own Health.
- **R-FOE-2 Solo foes.** For each player beyond two: +3 Health and +1 AP (maximum 6 AP). At half Health a solo foe changes behavior, unleashes an ability, or flees. No regeneration: a recovery is a once-per-scene dramatic pull.

## 10. What the engine does not do

The agent must handle these by hand (and log anything awkward as an `issue`):

- Position (a +/-1 you track and pass as `position`), the effect of Kinetic Ward (+1 Defense), Hush, Aether Sight and other non-damage spell effects.
- Quick-action brace timing across turns, and "hold 1 AP" interrupts.
- Rites, rituals, and Rite clocks (use the `clock` tool and the `check` tool with Soul + Rites).
- The digital layer beyond the mapping in R-DIG-6.
- Patron Favor and Debt (track in notes or in the character's `favor` and `debt` fields by narration).
- Advancement (Boon spending and marks) between sessions.
- Dying clocks (minutes) and stabilization: narrate, and use `heal` for stabilizing effects.
