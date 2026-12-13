# Troubleshooting

## Setup

| Symptom | Likely cause | Fix |
|---|---|---|
| `python` is not recognized | Python is not installed, or not on PATH | Try `py tools\setup_pack.py`. If neither works, install Python from python.org with "Add python.exe to PATH" ticked, then open a **new** PowerShell window |
| Typing `python` opens the Microsoft Store | Windows' placeholder for Python, not Python itself | Install Python (from python.org or the Store), then open a new PowerShell window |
| `Python 3.x is too old` | Python older than 3.8 | Install a current Python |
| `missing ...` | The pack was only partly unzipped, or setup was run from another folder | Unzip the whole pack, and run the setup from the pack folder |
| A `FAIL` line in the preflight | An engine problem on this machine | Send the whole setup output with your feedback |

## Claude Code and the engine

| Symptom | Likely cause | Fix |
|---|---|---|
| No `wyrdstar` tools; Claude says it has no dice engine | Setup not run, the server not approved, or Claude Code was open during setup | Run the setup, then close Claude Code completely and reopen it in the pack folder. Allow the `wyrdstar` server when asked |
| You declined the `wyrdstar` server by mistake | Claude Code remembers the choice | Command line: run `claude mcp reset-project-choices` in the pack folder, then restart `claude`. Desktop app: start a new session in the folder, or allow it from the session's MCP or connector settings |
| The tools worked, then stopped | You moved or renamed the folder, or changed Python | Run the setup again, then restart Claude Code |
| A permission prompt for every roll | Claude Code asks once per tool | Choose the option that stops asking for that tool |
| Claude gives a roll result without a tool call | The engine is not connected, or the agent broke the rules | Tell it: "Use the engine for every roll." If tools are missing, fix the connection first. Report it in FEEDBACK |
| `NO_SESSION` | No game has started | Ask the GM to start a new game |
| `STATE_CORRUPT` or `STATE_INCONSISTENT` | A game file was edited or damaged | Don't edit anything. The GM should stop and explain; recovery needs your explicit yes. Details: `rulesets\wyrd_star_new_gods\RECOVERY.md` |
| `ok: false` with "has N AP" or "needs N reserve" | A rules limit, not a bug | The GM tells you what your character can afford |

## During play

| Symptom | What to do |
|---|---|
| The GM speaks or decides for your character | Say so. It must undo it and ask you |
| The GM rolls for your character without asking first | Say so, and note it in FEEDBACK |
| The GM reveals something your character couldn't know | Note it in FEEDBACK (the spoiler section) without repeating the spoiler |
| The game gets slow or confused after a long session | Say "Let's stop here for today." Then open a new Claude Code conversation in the folder and say "Let's continue." The game picks up from its saved records |
| You want to start over | Close Claude Code, run `python tools\new_game.py --yes` |

If none of this helps, describe the problem in [FEEDBACK.md](FEEDBACK.md) (setup section) and send it.
