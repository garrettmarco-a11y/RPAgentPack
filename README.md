# Wyrd Star Tester Pack

Play a tabletop roleplaying game with Claude as your Game Master. You play one character; Claude runs the world, the other three party members, and a dice engine that makes every roll.

- **Game:** the Wyrd Star Magic System (Era of the New Gods), playtest rules.
- **Scenario:** *The Quiet Vault*, about two sessions.
- **You need:** Windows 10 or 11, Claude Code (the Code tab of the Claude desktop app, or the `claude` command line), and Python 3.8 or newer.

**Start here:** [QUICKSTART.md](QUICKSTART.md). If something goes wrong: [TROUBLESHOOTING.md](TROUBLESHOOTING.md). To send feedback: [FEEDBACK.md](FEEDBACK.md).

## What is in the pack

| Path | What it is |
|---|---|
| `CLAUDE.md` | Instructions Claude Code reads at the start of every conversation here |
| `CORE_RULES.md`, `MEMORY_PROTOCOL.md`, `GM_STYLE.md`, `PLAYER_PERSONAS.md` | The roleplay-agent framework: how the GM behaves, keeps records and voices characters |
| `ACTIVE_CAMPAIGN.md` | This game's configuration |
| `memory/` | The game's records (filled in as you play) |
| `rulesets/wyrd_star_new_gods/` | The Wyrd Star rules, the dice engine, the characters and the scenario |
| `tools/setup_pack.py` | One-time setup |
| `tools/new_game.py` | Start over with a fresh game |
| `tools/gm_viewer.py` | Optional: a read-only web page showing the party's current state |
| `templates/` | Fresh copies of the game files, used by `new_game.py` |

**Spoiler warning:** some files are for the GM's eyes only. The QUICKSTART lists them. Opening them spoils the game.

## Licences

- The framework (everything outside `rulesets/wyrd_star_new_gods/`, except the character profiles noted in that folder's licence): MIT, see [LICENSE](LICENSE).
- Wyrd Star (everything in `rulesets/wyrd_star_new_gods/`, the engine included): all rights reserved, shared with testers under the terms in [rulesets/wyrd_star_new_gods/LICENSE](rulesets/wyrd_star_new_gods/LICENSE).
