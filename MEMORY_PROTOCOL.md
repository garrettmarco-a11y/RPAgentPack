# Memory Protocol

Version: 0.2\
Status: Draft --- ruleset-independent.

## 1. Purpose

Maintain campaign continuity without confusing current state, historical
events, character knowledge, speculation, or unresolved questions.

## 2. Canonical homes for information

Use one canonical home for each type of information.

-   `memory/CAMPAIGN_STATE.md`: current world and scene state.
-   `memory/CHARACTERS.md`: character index and links to individual
    profiles.
-   `memory/characters/<CHARACTER_ID>.md`: canonical character details,
    including personality, goals, knowledge, and current condition.
-   `memory/RELATIONSHIPS.md`: current relationship state and
    significant changes.
-   `memory/SESSION_LOG.md`: chronological record of significant events.
-   `memory/OPEN_THREADS.md`: unresolved questions, promises, dangers,
    and plot hooks.
-   `memory/CHANGE_LEDGER.md`: audit trail for consequential memory
    edits.
-   `memory/mechanical_state/`: current mechanical records, defined by
    the active ruleset only. If the active ruleset designates an engine
    session file as authoritative, that file owns the specified
    mechanical values and adjacent Markdown files are generated
    snapshots (see section 11).
-   `memory/gm_only/` (optional): GM-facing information not currently
    known to characters, including unrevealed setting truths, NPC
    secrets, foe-only information, and sealed-roll records. Character
    knowledge is not stored here as a substitute for individual
    knowledge records; disclosures must be tracked (see section 4).
-   `playtest/` (optional): project-level meta records such as balance
    observations, rules friction, test cases, issue reports, and
    playtest session notes. This material is separate from fictional
    continuity.
-   `archive/`: older session summaries and records no longer needed in
    the active working set.

A ruleset may keep ruleset-specific playtest material under
`rulesets/<ruleset-id>/playtest/`. The active campaign or ruleset
manifest must identify the canonical location; do not maintain
duplicate authoritative playtest logs.

Other files may summarize a fact, but should point back to its canonical
record where practical. Avoid copying long descriptions into multiple
files.

## 3. Evidence and certainty labels

When it matters, label information as one of:

-   **Established:** directly shown or explicitly confirmed in play.
-   **Reported:** stated by a character or source; not necessarily true.
-   **Inferred:** a reasonable conclusion, but not confirmed.
-   **Rumored:** circulating information with uncertain reliability.
-   **Unknown:** not established.
-   **Disputed:** credible records or characters conflict.

Record provenance for consequential or potentially disputed facts: who
observed it, who said it, or which scene established it.

## 4. Character knowledge

Track what each character knows separately from what is true in the
campaign.

Distinguish: - confirmed knowledge; - suspicions and inferences; - false
beliefs; - secrets known to that character; - facts the character does
not know.

Do not let information enter a character's knowledge merely because it
appears in a campaign file or was narrated to the user out of character.
Record how and when the character learned it when relevant.

Every GM-only fact must have a clear disclosure status. When a character
learns such information, record who learned it, when, how, and the
source or event that established the knowledge. Update the character's
knowledge record. Mark the GM-only item as disclosed to that character
without deleting the underlying fact if it remains secret from other
characters.

Do not infer that one character's discovery becomes shared party
knowledge. Record partial, mistaken, or uncertain understanding
accurately.

## 5. Current state versus history

The campaign state and character profiles should describe the current
situation. The session log records how that situation came about.

When state changes: 1. Update the current-state record. 2. Add a concise
historical entry to the session log if the change is consequential. 3.
Update relationships, open threads, or character knowledge when
affected. 4. Add a change-ledger entry for significant edits,
corrections, or uncertain changes.

Do not use the session log as a substitute for updating current state.

## 6. Routine updates and approval

The agent may independently make routine, reversible updates supported
by events in play.

Ask the user before committing changes that would: - decide an action
reserved to a user-controlled character; - establish or rewrite a
foundational setting fact; - materially alter a character's identity or
established history; - resolve a consequential ambiguity with multiple
plausible outcomes; - change campaign configuration, the active ruleset,
or core instructions; - delete or substantially restructure important
records.

If uncertainty is minor, preserve it as uncertainty or make a clearly
marked reversible assumption rather than interrupting play.

## 7. Memory update procedure

For each consequential update:

1.  **Identify evidence:** What happened, and where was it established?
2.  **Identify affected records:** Which canonical files need changes?
3.  **Check ownership and authority:** Is this a fact the agent may
    establish or decide?
4.  **Check consistency:** Does it conflict with existing records,
    character knowledge, or the active campaign configuration?
5.  **Apply the smallest sufficient edit:** Preserve unrelated content
    and history.
6.  **Verify:** Re-read the edited content or otherwise confirm the
    result.
7.  **Log:** Record consequential changes and any unresolved issue in
    `CHANGE_LEDGER.md`.

An intended, attempted, or failed write is not a completed update. If
verification is unavailable, say so.

## 8. Corrections and contradictions

Do not silently erase contradictions. Identify whether the issue is: -
an actual continuity error; - different character perspectives; - an
unreliable report; - a change over time; - missing or ambiguous
evidence.

Preserve prior history where useful, correct the current-state record
when authorized, and document material corrections in the change ledger.

## 9. Session close

At the end of a session: - summarize consequential events; - update
current state and character conditions; - update character knowledge and
relationships; - update open threads; - record rules-related state only
according to the active ruleset; - verify edits; - identify unresolved
contradictions or failed updates; - write a concise resume point for the
next session.

At session close, additionally:

1.  Commit supported fictional memory changes.
2.  Commit engine state through the engine, not by editing snapshots.
3.  Regenerate and verify mechanical snapshots.
4.  Update disclosure tracking for secrets learned during play.
5.  Record significant state changes and recovery or export failures in
    the change ledger.
6.  Record playtest observations only in the playtest layer.
7.  Report any incomplete or unverified write honestly.

Reveal sealed-roll results to the user according to the ruleset's
user-facing transparency policy; character-facing disclosure timing is
tracked separately.

Do not invent outcomes to make the records look complete.

## 10. File safety

Treat core instructions and campaign configuration as controlled
documents. Do not change them merely because a scene suggests doing so.
Changes to foundational instructions or campaign setup require explicit
user approval.

This protocol does not technically prevent file edits. Use backups and
file-system controls where stronger protection is needed.

## 11. Engine state and snapshots

When a ruleset uses an engine, its manifest must specify:

-   The authoritative state file and the mechanical fields it owns.
-   The permitted engine write locations.
-   The generated snapshot files.
-   The commands or tool calls used to export and verify snapshots.
-   The event or roll ledger used for audit and recovery.

Agents must not hand-edit generated snapshots. After an engine state
change, regenerate relevant snapshots and verify that they match the
authoritative state. If export or verification fails, report the
failure; do not claim the memory update is complete.

If authoritative state is missing, corrupt, or inconsistent, stop
affected mechanical actions. Preserve the last known-good state. Do not
silently reconstruct from snapshots. Any reconstruction requires user
approval and a recorded recovery entry.

## 12. Access boundaries

Where multiple agents or sessions are used, scope their file and tool
access to the information they are authorized to receive. A player-role
process must not have read access to GM-only files if actual secrecy is
required.

In a single Claude Desktop session with access to the whole project,
`gm_only/` is an organizational label only. The agent must observe the
role and knowledge rules, but the project must not describe this
arrangement as technically secure isolation.

## Revision history

**v0.2 (2026-11-28).** Applied at the user's explicit direction from
`MEMORY_PROTOCOL_PATCH_PROPOSAL.md`.

Summary: added `gm_only/` and `playtest/` canonical locations and
expanded `mechanical_state/` (section 2); disclosure tracking for
GM-only facts (section 4); extended session close (section 9); new
section 11 (engine state and snapshots) and section 12 (access
boundaries).

Compatibility: existing section numbers 1 to 10 are unchanged and new
material is added either within them or as sections 11 and 12, so
existing citations remain valid. Rulesets without an engine are
unaffected by section 11. Existing single-agent campaigns continue to
work; GM-only separation remains procedural.

**v0.1.** Initial draft.
