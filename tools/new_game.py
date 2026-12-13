#!/usr/bin/env python3
"""Start a fresh Wyrd Star game: put the current game aside and restore the starting files.

    python tools\\new_game.py          # shows what it would do, changes nothing
    python tools\\new_game.py --yes    # does it

What --yes does:
  1. Moves the current game into saves\\game_<date-time>\\ : the whole memory\\ folder (story records,
     engine state, GM-only files) and ACTIVE_CAMPAIGN.md. Nothing is deleted.
  2. Copies fresh files from templates\\ : memory\\ and ACTIVE_CAMPAIGN.md.

Close Claude Code (or at least end the game session) before running it. Afterwards, start Claude Code
in this folder and ask for a new game.
"""
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(ROOT, "templates")
MOVES = ["memory", "ACTIVE_CAMPAIGN.md"]


def main(argv):
    for name in MOVES:
        if not os.path.exists(os.path.join(TEMPLATES, name)):
            print("Missing templates\\%s. The pack is incomplete; nothing was changed." % name)
            return 1
    dest = os.path.join(ROOT, "saves", "game_" + time.strftime("%Y-%m-%d_%H%M%S"))
    present = [n for n in MOVES if os.path.exists(os.path.join(ROOT, n))]
    print("This will:")
    for n in present:
        print("  move   %s  ->  %s" % (n, os.path.relpath(os.path.join(dest, n), ROOT)))
    for n in MOVES:
        print("  copy   templates\\%s  ->  %s" % (n, n))
    if "--yes" not in argv:
        print("\nNothing changed. Run again with --yes to do it.")
        return 0
    os.makedirs(dest)
    for n in present:
        shutil.move(os.path.join(ROOT, n), os.path.join(dest, n))
    for n in MOVES:
        src = os.path.join(TEMPLATES, n)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(ROOT, n))
        else:
            shutil.copy2(src, os.path.join(ROOT, n))
    print("\nDone. Your previous game is in %s" % os.path.relpath(dest, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
