# Set up CET skills on your computer

This gets CET's shared Claude skills onto your computer and keeps them up to date every Sunday. It takes about a minute, once.

Repository: https://github.com/emdan310/CET-skills

## Steps

1. **Accept the invitation** to the repository: it's in your email, or at https://github.com/notifications.
2. **Install the GitHub CLI**: download it from https://cli.github.com and open the installer. Skip this if you already have it.
3. **Paste this in Terminal** (Cmd+Space, type Terminal, press Enter):

   ```bash
   (gh auth status >/dev/null 2>&1 || gh auth login --web -h github.com -p https) && ([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh
   ```

   If it asks, approve the sign-in in the browser window that opens. Then you'll see:

   - **"You're connected and syncing"**, followed by every skill you now have and what it does: done. Start a new Claude Code conversation to use them.
   - **"It didn't work: …"**: the rest of the line says what to fix. Fix it and paste the same line again.

From then on, skills update every Sunday by themselves (or when the computer next wakes), and a notification tells you when something new arrives. To get updates sooner, say "sync my skills" to Claude Code. To share a skill with the team, say "publish this skill".

Prefer daily updates? Run `~/.cet-skills/install.sh --daily`. To stop the automatic sync, run `~/.cet-skills/install.sh --uninstall`.

## Or let Claude Code do it

Open **Claude Code on your computer** (the desktop app or the terminal, not a cloud session, which can't reach your computer) and paste:

```
Set me up for CET skills: run  (gh auth status >/dev/null 2>&1 || gh auth login --web -h github.com -p https) && ([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh  and reply with one line saying whether it worked, then every skill now available as a bullet: the name in bold and its one-line summary.
```

## What you need first

- **A Mac or Linux computer.** On Windows, see "Windows" below.
- **A GitHub account** that has been invited to the repository.
- **git and Python 3.9 or newer.** Macs usually have them; if not, the setup line tells you to run `xcode-select --install`.

## Windows

Run these in PowerShell, then add a weekly scheduled task in Claude on your computer using the prompt in `SCHEDULED_TASK.md`:

```powershell
git clone https://github.com/emdan310/CET-skills.git $HOME\.cet-skills
```

```powershell
python $HOME\.cet-skills\sync.py
```

## If something goes wrong

| What you see | What to do |
| --- | --- |
| "isn't signed in to GitHub" or "can't reach the CET skills repository" | Accept the GitHub invitation, then paste the setup line again. |
| `gh: command not found` | Install the GitHub CLI from https://cli.github.com (step 2). |
| `python3: command not found` | On Windows, use `python`. On a Mac, run `xcode-select --install` to get it. |
| "Needs a look: … edited on this computer" | You changed a CET skill yourself, so the new version wasn't installed. To take the new version and drop your change, run `python3 ~/.cet-skills/sync.py --force`. |
| "Needs a look: … your own skill with this name" | You have a personal skill with the same name. Rename yours if you want the CET one. |
| Claude doesn't seem to use a skill | Start a new conversation; skills load at the start of one. Check the skill's folder is in `~/.claude/skills`. |

## For Claude, when setting someone up

- This must run on the person's own computer. If you're in a cloud session or a sandbox rather than on their computer, don't clone or install anything: reply in one line, "This needs to run on your computer: open Terminal and paste the line at the top of SETUP.md."
- On their computer, run the one-line install above. Reply with one line saying it worked, then every skill from the "Your CET skills" lines as a bullet: the name in bold, then its summary. Don't narrate the steps.
- If it says "It didn't work", repeat that line and stop. Don't try other ways to download or install the skills.
- Don't edit skill files, and don't use `--force` unless the person asks.
