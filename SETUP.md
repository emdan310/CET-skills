# Set up CET skills on your computer

This gets CET's shared Claude skills onto your computer and keeps them up to date every Sunday. It takes about a minute, once.

Repository: https://github.com/emdan310/CET-skills

## Steps

1. **Accept the invitation** to the repository: it's in your email, or at https://github.com/notifications.
2. **Open Claude Code on your computer**, in the desktop app or the terminal. It has to run on your computer, not as a cloud session: a cloud session can't install anything on your computer.
3. **Paste this** and send it:

   ```
   Set me up for CET skills on this computer.
   - If you're running in the cloud rather than on my computer, tell me that in one line and stop.
   - If the gh command is missing, install it with brew install gh if Homebrew is here; otherwise tell me in one line to install the GitHub CLI from https://cli.github.com, and stop.
   - If gh auth status says I'm not signed in, run gh auth login --web -h github.com -p https in the background, show me the one-time code and the link from its output, and wait for it to finish.
   - Then run: ([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh
   - Reply with "You're connected and syncing. Your skills update automatically every Sunday at 10:00.", then the heading "### Your available CET skills", then every skill from the "Your CET skills" lines as a bullet: the name in bold, then its summary. If it printed "It didn't work", reply with only that line. Nothing else.
   ```

4. **If Claude shows you a code**, open the link it gives, paste the code, and approve. This only happens the first time.

You'll get back:

> You're connected and syncing. Your skills update automatically every Sunday at 10:00.
>
> ### Your available CET skills
>
> - **Meeting recap**: Turns raw meeting notes or a transcript into a short recap with decisions, action items and open questions.
> - **Quick TL;DR**: Turns any long text into a three-line TL;DR.
> - …and every other skill you now have.

## After setup

- **Every Sunday**, your computer pulls new and updated skills by itself (or when it next wakes). A Mac notification says what arrived.
- **In your chat**: whatever Claude Code chat you're in, new or ongoing, Claude's next reply starts with what's new and the full list of skills, names in bold with a one-line summary. Each update is shown once.
- **Any time**: say "sync my skills" to get updates right away, or "publish this skill" to share one with the team.

Prefer daily updates? Say "switch my CET skills sync to daily" in Claude Code (it runs `~/.cet-skills/install.sh --daily`).

## Without Claude Code

Paste this in Terminal instead. It does the same, with one line of result:

```bash
(gh auth status >/dev/null 2>&1 || gh auth login --web -h github.com -p https) && ([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh
```

## What you need first

- **A Mac or Linux computer.** On Windows, see "Windows" below.
- **A GitHub account** that has been invited to the repository.
- **git and Python 3.9 or newer.** Macs usually have them; if not, setup tells you to run `xcode-select --install`.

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
| `gh: command not found` | Install the GitHub CLI from https://cli.github.com, then try again. |
| `python3: command not found` | On Windows, use `python`. On a Mac, run `xcode-select --install` to get it. |
| "Needs a look: … edited on this computer" | You changed a CET skill yourself, so the new version wasn't installed. To take the new version and drop your change, run `python3 ~/.cet-skills/sync.py --force`. |
| "Needs a look: … your own skill with this name" | You have a personal skill with the same name. Rename yours if you want the CET one. |
| Claude doesn't seem to use a skill | Start a new conversation; skills load at the start of one. Check the skill's folder is in `~/.claude/skills`. |

## For Claude, when setting someone up

- This must run on the person's own computer. In a cloud session or a sandbox, don't clone or install anything: reply in one line, "This needs Claude Code running on your computer, not a cloud session."
- Follow the prompt in step 3 above. For GitHub sign-in, run `gh auth login --web -h github.com -p https` in the background, give the person the one-time code and link, and wait for it to finish.
- Reply only with "You're connected and syncing. Your skills update automatically every Sunday at 10:00." (say "every day" instead if setup printed that), then the heading "### Your available CET skills", then every skill from the "Your CET skills" lines as a bullet, the name in bold and its summary. If setup printed "It didn't work", reply with only that line and stop. Don't narrate the steps or try other ways to install the skills.
- Don't edit skill files, and don't use `--force` unless the person asks.
