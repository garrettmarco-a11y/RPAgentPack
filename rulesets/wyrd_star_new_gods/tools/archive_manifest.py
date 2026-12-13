#!/usr/bin/env python3
"""Write or check MANIFEST.sha256 for an archived run (CHG-076).

Run close (GM):   py tools/archive_manifest.py write <archive/runs/RUN_ID>
Check (anyone):   py tools/archive_manifest.py check <archive/runs/RUN_ID>

The manifest lists every file in the run folder (sha256sum format, / separators). The analyst role's verify_state
recomputes it. Record the manifest's own SHA-256 in the run's CHG entry, so a later edit to the manifest shows.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
from wyrdstar import session as S  # noqa: E402


def main(argv):
    if len(argv) != 2 or argv[0] not in ("write", "check") or not os.path.isdir(argv[1]):
        print(__doc__)
        return 2
    if argv[0] == "write":
        if os.path.exists(os.path.join(argv[1], S.MANIFEST)):
            print(json.dumps({"ok": False, "error": "A manifest already exists; it is never overwritten. Nothing was changed."}))
            return 1
        print(json.dumps(dict(S.write_manifest(argv[1]), ok=True)))
        return 0
    r = S.check_manifest(argv[1])
    print(json.dumps(r))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
