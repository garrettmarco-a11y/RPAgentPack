#!/usr/bin/env python3
"""Set up the Wyrd Star tester pack on this computer.

Run it from the pack folder with the Python you want the game engine to use:

    python tools\\setup_pack.py
    (or)  py tools\\setup_pack.py

What it does:
  1. Checks that this Python is 3.8 or newer.
  2. Writes .mcp.json, which tells Claude Code how to start the game engine (the `wyrdstar` MCP server),
     using this Python's full path and this folder's full path. An existing, different .mcp.json is kept
     as .mcp.json.bak.
  3. Runs the engine's preflight (tools/smoke_test.py in the ruleset). It uses a temporary folder and never
     touches your game.

It installs nothing and changes nothing outside this folder. Run it again whenever you move the folder or
change your Python install.
"""
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULESET = os.path.join(ROOT, "rulesets", "wyrd_star_new_gods")
SERVER = os.path.join(RULESET, "tools", "mcp_server.py")
SMOKE = os.path.join(RULESET, "tools", "smoke_test.py")
MCP_JSON = os.path.join(ROOT, ".mcp.json")
STATE = os.path.join(ROOT, "memory", "mechanical_state", "session.json")


def say(msg=""):
    print(msg)
    sys.stdout.flush()


def fail(msg):
    say("\nSETUP FAILED: " + msg)
    say("See TROUBLESHOOTING.md.")
    sys.exit(1)


def main():
    say("Wyrd Star tester pack setup\n" + "-" * 40)
    ver = "%d.%d.%d" % sys.version_info[:3]
    if sys.version_info < (3, 8):
        fail("Python %s is too old. Install Python 3.8 or newer from python.org." % ver)
    say("Python %s at %s" % (ver, sys.executable))

    for need in (SERVER, SMOKE, os.path.join(ROOT, "CORE_RULES.md"), os.path.join(ROOT, "ACTIVE_CAMPAIGN.md")):
        if not os.path.isfile(need):
            fail("missing %s. Unzip the whole pack and run this from its folder." % os.path.relpath(need, ROOT))

    config = {"mcpServers": {"wyrdstar": {
        "type": "stdio",
        "command": sys.executable,
        "args": [SERVER],
        "env": {"WYRDSTAR_STATE": STATE, "WYRDSTAR_ROLE": "gm"},
    }}}
    text = json.dumps(config, indent=2) + "\n"
    if os.path.isfile(MCP_JSON):
        with io.open(MCP_JSON, encoding="utf-8") as f:
            old = f.read()
        if old != text:
            with io.open(MCP_JSON + ".bak", "w", encoding="utf-8") as f:
                f.write(old)
            say("Kept the previous .mcp.json as .mcp.json.bak")
    with io.open(MCP_JSON, "w", encoding="utf-8") as f:
        f.write(text)
    say("Wrote .mcp.json (engine server: wyrdstar)")

    say("\nRunning the engine preflight...\n")
    r = subprocess.run([sys.executable, SMOKE], cwd=RULESET)
    if r.returncode != 0:
        fail("the engine preflight reported a problem (see the FAIL lines above).")

    say("\n" + "-" * 40)
    say("Setup complete.")
    say("Next: open this folder in Claude Code, approve the `wyrdstar` server when asked,")
    say("and follow QUICKSTART.md from step 4.")


if __name__ == "__main__":
    main()
