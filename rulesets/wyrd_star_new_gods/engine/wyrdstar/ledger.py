"""Integrity layer: append-only hash-chained ledgers, atomic state writes, last-known-good recovery.

What this gives you (and what it does not)
------------------------------------------
* TAMPER-EVIDENT, not tamper-proof. Anyone with file access can edit any file. These checks make silent edits
  detectable: a hand edit of the state file, a rewritten ledger line, or a missing line is reported.
* NOT access control. A process that can read `memory/gm_only/` can read the sealed ledger. Secrecy between
  roles needs separate sessions and scoped permissions (not set up in the tester pack). Do not describe this layer as isolation.

Files (next to the authoritative state file, `<state_dir>`):
  session.json                 authoritative mechanical state (owned by the engine)
  event_ledger.jsonl           append-only hash chain: one event per engine call, with the state hash after it
  session.last_good.json       the last state that was verified consistent with the ledger
  session.corrupt.N.json       a state set aside during user-approved recovery
  previous_N/                  an earlier session, archived (never overwritten) when a new session starts
Sealed rolls (hidden from characters, never from the user), in the sibling `gm_only` folder:
  sealed_ledger.jsonl          append-only hash chain of sealed rolls and their character-facing disclosures
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import socket
import time
import uuid
from typing import Any, Dict, Iterator, List, Optional, Tuple

GENESIS = "0" * 64


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def state_hash(state: dict) -> str:
    return sha(canonical(state))


def paths(state_path: str) -> Dict[str, str]:
    d = os.path.dirname(os.path.abspath(state_path))
    parent = os.path.dirname(d)
    if os.path.basename(d) == "mechanical_state" and os.path.basename(parent) == "memory":
        gm = os.path.join(parent, "gm_only")
    else:
        gm = os.path.join(d, "gm_only")
    return {"dir": d, "state": os.path.abspath(state_path), "event": os.path.join(d, "event_ledger.jsonl"),
            "last_good": os.path.join(d, "session.last_good.json"), "gm_dir": gm,
            "sealed": os.path.join(gm, "sealed_ledger.jsonl")}


def project_root_for(state_path: str) -> Optional[str]:
    """If the state file is <root>/memory/mechanical_state/session.json, return <root>."""
    d = os.path.dirname(os.path.abspath(state_path))
    parent = os.path.dirname(d)
    if os.path.basename(d) == "mechanical_state" and os.path.basename(parent) == "memory":
        return os.path.dirname(parent)
    return None


# ----------------------------------------------------------------------------- session lock
# One engine call at a time per session, across processes (for example a Claude Desktop engine and a Claude Code
# engine pointed at the same state file). The lock is a file created with O_EXCL next to the state file and held for
# the whole call: load, verify, run, save, ledger. An engine that predates the lock does not take it; restart every
# engine after upgrading. A lock older than LOCK_STALE_AFTER seconds is treated as left behind by a crashed process.
LOCK_TIMEOUT = 15.0
LOCK_STALE_AFTER = 120.0


class LockBusy(Exception):
    """Another process holds the session lock and did not release it within the timeout."""


def lock_path(state_path: str) -> str:
    return os.path.abspath(state_path) + ".lock"


def _read_lock(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.loads(f.read() or "{}")
    except (OSError, ValueError):
        return {}


@contextlib.contextmanager
def session_lock(state_path: str, timeout: Optional[float] = None, stale_after: Optional[float] = None) -> Iterator[dict]:
    timeout = LOCK_TIMEOUT if timeout is None else timeout
    stale_after = LOCK_STALE_AFTER if stale_after is None else stale_after
    path = lock_path(state_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    me = {"pid": os.getpid(), "host": socket.gethostname(), "time": time.time(), "token": uuid.uuid4().hex}
    deadline = time.monotonic() + timeout
    broke_stale = None
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except (FileExistsError, PermissionError):      # PermissionError: Windows, lock file being deleted
            try:
                age = time.time() - os.path.getmtime(path)
            except OSError:
                if time.monotonic() >= deadline:
                    raise LockBusy("could not create %s" % path)
                continue                                 # released between our two calls: try again
            if age > stale_after:
                holder = _read_lock(path)
                # Re-check just before removing, so a fresh lock taken by another waiter in between is left alone.
                # (A tiny window remains; stale locks only follow a crash, so this is acceptable.)
                if _read_lock(path).get("token") == holder.get("token"):
                    try:
                        os.remove(path)
                        broke_stale = holder or {"unknown": True}
                    except OSError:
                        pass
                continue
            if time.monotonic() >= deadline:
                raise LockBusy("held by %s" % (_read_lock(path) or "an unknown process"))
            time.sleep(0.02)
            continue
        try:
            os.write(fd, canonical(me).encode("utf-8"))
        finally:
            os.close(fd)
        break
    info = dict(me, broke_stale_lock=broke_stale)
    try:
        yield info
    finally:
        if _read_lock(path).get("token") == me["token"]:
            try:
                os.remove(path)
            except OSError:
                pass


# ----------------------------------------------------------------------------- atomic writes
def _tmp_name(path: str) -> str:
    """A temp name unique to this process and write, so two writers never share (or delete) each other's temp file."""
    return "%s.%d.%s.tmp" % (path, os.getpid(), uuid.uuid4().hex[:12])


def _replace(tmp: str, path: str) -> None:
    """os.replace, retried briefly: on Windows it fails while another process has the target open."""
    for attempt in range(25):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 24:
                raise
            time.sleep(0.02)


def atomic_write_json(path: str, obj: Any) -> None:
    """Write JSON to a temp file, read it back and compare, then replace. Raises OSError on any failure."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = _tmp_name(path)
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        with open(tmp, encoding="utf-8") as f:
            back = json.load(f)
        if canonical(back) != canonical(obj):
            raise OSError("read-back verification failed for %s" % path)
        _replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def atomic_write_text(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = _tmp_name(path)
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        with open(tmp, encoding="utf-8") as f:
            if f.read() != text:
                raise OSError("read-back verification failed for %s" % path)
        _replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def copy_atomic(src: str, dst: str) -> None:
    """Copy src over dst via a unique temp file and a replace."""
    tmp = _tmp_name(dst)
    try:
        shutil.copy2(src, tmp)
        _replace(tmp, dst)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def tail_hash(path: str) -> Optional[str]:
    t = tail(path)
    return t.get("hash") if t else None


# ----------------------------------------------------------------------------- hash-chained ledgers
def read_jsonl(path: str) -> List[dict]:
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError("%s line %d is not valid JSON: %s" % (os.path.basename(path), i, e))
    return out


def entry_hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "hash"}
    return sha(body["prev"] + canonical(body))


def tail(path: str) -> Optional[dict]:
    entries = read_jsonl(path)
    return entries[-1] if entries else None


def append(path: str, entry: dict) -> dict:
    """Append one entry to a hash-chained ledger and fsync. Never rewrites earlier lines."""
    entries = read_jsonl(path)
    prev = entries[-1]["hash"] if entries else GENESIS
    e = dict(entry)
    e["seq"] = len(entries) + 1
    e["prev"] = prev
    e["hash"] = entry_hash(e)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(canonical(e) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return e


def verify_chain(path: str) -> Dict[str, Any]:
    """Recompute every hash and link. Reports the first problems found."""
    errors: List[str] = []
    try:
        entries = read_jsonl(path)
    except ValueError as e:
        return {"ok": False, "count": 0, "tail_hash": None, "errors": [str(e)]}
    prev = GENESIS
    for i, e in enumerate(entries, 1):
        if e.get("seq") != i:
            errors.append("entry %d has seq %s (a line was removed, added, or reordered)" % (i, e.get("seq")))
        if e.get("prev") != prev:
            errors.append("entry %d does not link to the previous entry" % i)
        if e.get("hash") != entry_hash(e):
            errors.append("entry %d content does not match its hash (edited)" % i)
        prev = e.get("hash", prev)
        if len(errors) >= 5:
            break
    return {"ok": not errors, "count": len(entries), "tail_hash": entries[-1]["hash"] if entries else None, "errors": errors}


# ----------------------------------------------------------------------------- consistency, backups, recovery
def check_consistency(state: dict, state_path: str) -> Dict[str, Any]:
    """Does the state on disk match the tail of the event ledger? (cheap: checks the tail only)"""
    P = paths(state_path)
    if not os.path.exists(P["event"]):
        return {"consistent": True, "adopt": True, "reason": "no ledger yet (will be created on the next mechanical call)"}
    try:
        t = tail(P["event"])
    except ValueError as e:
        return {"consistent": False, "adopt": False, "reason": "event ledger unreadable: %s" % e}
    if t is None:
        return {"consistent": True, "adopt": True, "reason": "empty ledger"}
    if t.get("hash") != entry_hash(t):
        return {"consistent": False, "adopt": False, "reason": "the last event-ledger entry was edited"}
    h = state_hash(state)
    if t.get("state_hash") != h:
        return {"consistent": False, "adopt": False,
                "reason": "the state file does not match the ledger (ledger expects %s..., file is %s...). It was edited outside the engine, or is corrupt."
                          % (str(t.get("state_hash"))[:12], h[:12])}
    return {"consistent": True, "adopt": False, "reason": "state matches ledger tail #%s" % t.get("seq")}


def archive_previous(state_path: str) -> Optional[str]:
    """Move any existing session files into previous_N/ so a new session never overwrites an audit trail."""
    P = paths(state_path)
    have = [p for p in (P["state"], P["event"], P["last_good"]) if os.path.exists(p)]
    if not have and not os.path.exists(P["sealed"]):
        return None
    # Next number after every existing previous_N in BOTH folders, so archive numbers keep increasing even after older
    # archives are moved away, and a GM-side folder left behind is never reused (its files would be overwritten).
    taken = [0]
    for folder in (P["dir"], P["gm_dir"]):
        if os.path.isdir(folder):
            for name in os.listdir(folder):
                if name.startswith("previous_") and name[len("previous_"):].isdigit():
                    taken.append(int(name[len("previous_"):]))
    n = max(taken) + 1
    dest = os.path.join(P["dir"], "previous_%d" % n)
    os.makedirs(dest)
    for p in have:
        shutil.move(p, os.path.join(dest, os.path.basename(p)))
    if os.path.exists(P["sealed"]):
        gdest = os.path.join(P["gm_dir"], "previous_%d" % n)
        os.makedirs(gdest, exist_ok=True)
        shutil.move(P["sealed"], os.path.join(gdest, os.path.basename(P["sealed"])))
    return "previous_%d" % n


def next_corrupt_name(state_path: str) -> str:
    P = paths(state_path)
    n = 1
    while os.path.exists(os.path.join(P["dir"], "session.corrupt.%d.json" % n)):
        n += 1
    return os.path.join(P["dir"], "session.corrupt.%d.json" % n)
