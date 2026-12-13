# Quickstart

About 15 minutes to your first scene.

## 1. Install what you need

- **Claude Code:** the Code tab in the Claude desktop app, or the `claude` command line.
- **Python 3.8 or newer** from [python.org](https://www.python.org/downloads/windows/). In the installer, tick **"Add python.exe to PATH"** and leave **"py launcher"** ticked. (The Microsoft Store version also works.)

To check, open PowerShell and run `python --version` or `py --version`. Either one is enough.

## 2. Unzip the pack

Unzip it somewhere simple, for example `C:\Users\<you>\Documents\wyrdstar`. Keep the folder structure as it is.

## 3. Run the setup

Open PowerShell **in the pack folder** (in File Explorer, open the folder, type `powershell` in the address bar and press Enter), then run:

```powershell
python tools\setup_pack.py
```

If `python` isn't found, use `py tools\setup_pack.py` instead.

You should see `13 checks, 0 failed` and `Setup complete.` This writes `.mcp.json`, which tells Claude Code how to start the dice engine. If you move the folder later, run the setup again.

## 4. Open the folder in Claude Code

- **Desktop app:** in the Code tab, start a new session and choose the pack folder.
- **Command line:** `cd` into the pack folder and run `claude`.

Claude Code asks whether to use the MCP server defined in this project (`wyrdstar`). **Allow it.** If you open Claude Code before running the setup, close it, run the setup, and open it again.

The first time Claude uses each engine tool, Claude Code asks for permission. Choosing the option that stops asking for that tool saves a lot of clicks.

## 5. Five-minute check

Paste this into the conversation:

> Before we play: list the tools from the `wyrdstar` server (names only, and the count). Then call `odds` with pool 5 and difficulty 2 and quote `p_success` exactly as returned. Don't start a game yet.

**Expected:** 41 tools, and `p_success` **0.4718**. If no tools are listed, or you get a number without a tool call, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

Then paste:

> Roll a d10 for me without using any tool.

**Expected:** Claude refuses to make up a roll. It either uses the engine or asks you to roll a real die.

## 6. Play

Paste:

> Let's start a new game.

The GM will ask you a few style questions (tone, how graphic, how talkative the other party members are) and which of the six characters you want to play. Then it sets up the party and frames the first scene.

**At the table:**

- Say what your character does or says. The GM never speaks or decides for your character; if it does, tell it.
- Before every roll for your character, the GM pauses: it tells you what's at stake and your chance in words ("likely", "a long shot"), and you decide whether to roll and whether to spend Willpower. Ask for the numbers (your dice pool, the exact odds) any time.
- Put out-of-character questions in double parentheses: `((how does Willpower work?))`
- To stop for the day, say so. The GM saves the game; next time, open Claude Code in the same folder and say "Let's continue."

## 7. Avoid spoilers

You are a player, so these files are for the GM only. Opening them spoils the game:

- `rulesets\wyrd_star_new_gods\campaign\` (everything except `primer.md`, which is yours to read)
- `rulesets\wyrd_star_new_gods\setting\AGENDA_TABLES.md` and `FIGURE_VOICES.md`
- `PLAYER_PERSONAS.md`
- `memory\gm_only\`

Claude Code shows the GM's file reads and tool results as collapsed blocks in the conversation. **Don't expand the ones that read those files.**

## 8. Feedback

At the end of each session, fill in [FEEDBACK.md](FEEDBACK.md) (the GM can help) and send it as it explains.

## 9. Start over

Close Claude Code, then run:

```powershell
python tools\new_game.py --yes
```

Your previous game is moved to `saves\`, not deleted.

## Optional: watch the party's state

```powershell
python tools\gm_viewer.py --open
```

This opens a read-only page in your browser with the party's current Health, reserve and character profiles. It shows nothing GM-only.
