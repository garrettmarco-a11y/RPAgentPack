# Recovery Procedure: engine state

Applies to the authoritative file `memory/mechanical_state/session.json` and its ledgers. Follows `MEMORY_PROTOCOL.md` at the project root.

## What the engine checks on every mechanical call

1. The state file parses.
2. The hash of the state file equals the `state_hash` in the **last event-ledger entry**, and that entry's own hash is intact.

If either check fails, the engine **refuses the call** (`STATE_CORRUPT` or `STATE_INCONSISTENT`) and tells the agent to stop. Read-only tools (`session_state`, `odds`, `verify_state`, `sealed_inspect`) still work, and they **never write**. A read-only call cannot repair, hide, or "heal" an inconsistency.

After every successful call the engine: writes the new state to a temp file, reads it back, and replaces the file atomically; keeps the **pre-call, verified state** as `session.last_good.json`; and appends the ledger event with the new state hash. If the save fails, the previous state stays intact and the call is reported as failed.

## When the agent sees STATE_CORRUPT or STATE_INCONSISTENT

1. **Stop** the affected mechanical actions. Do not narrate outcomes that depended on them.
2. **Preserve** every file. Do not delete, rename, or "tidy" anything.
3. **Do not** reconstruct the state from the Markdown snapshots, from memory, or from the chat. Snapshots are projections, not a source of truth.
4. Run `verify_state` and **report** to the user: what failed, which files, and what the ledger and `session.last_good.json` show.
5. **Ask the user** how to proceed. Recovery needs their explicit approval.

## Recovery (user approval required)

With the user's explicit approval, call `recover_state` with `action: "restore_last_good"`, `user_approval` (the user's own words, quoted), and `reason`. The engine then:

- copies the current (suspect) state to `session.corrupt.N.json`, **never deleting it**;
- restores `session.last_good.json` atomically;
- appends a **recovery event** to the ledger, recording the approval text, the reason, the restored state's hash, and the file it set aside.

Afterwards: run `verify_state` and `mechanics_export`; tell the user exactly what was lost (calls made after the last-good state appear in the ledger but not in the restored state); record the recovery decision and the verification result in `memory/CHANGE_LEDGER.md` (status Applied or Verified).

If `session.last_good.json` is missing or unreadable, recovery is refused (`NO_LAST_GOOD`). Do not improvise a replacement. Report to the user.

## Sealed ledger problems

If `verify_state` reports a broken sealed-ledger chain, **do not alter or rebuild it**. Report it to the user. Sealed rolls already made stand as recorded. A tampered chain means some entry was edited, deleted, or reordered; the user decides what to trust.

## Backups

- Keep a copy of `memory/mechanical_state/` and `memory/gm_only/` at the end of each session. The ledgers and the seed make a session fully auditable.
- Starting a new session (`session_new`) **archives** the old session files into `previous_N/` folders instead of overwriting them.

## What this does not protect against

Anyone with file access can edit any file, including the ledgers and the backup. The checks make silent edits **detectable**; they do not prevent them. For stronger protection use file-system permissions and an off-site backup.
