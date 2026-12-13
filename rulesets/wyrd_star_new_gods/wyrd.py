#!/usr/bin/env python3
"""Convenience wrapper: python wyrd.py call <tool> '<json args>' [--state PATH] [--seed N] [--player-safe]
                         python wyrd.py odds <pool> <difficulty>
                         python wyrd.py tools"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine"))
from wyrdstar.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
