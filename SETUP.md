# Set up CET skills on your computer

This gets CET's shared Claude skills onto your computer and keeps them up to date every Sunday. It takes about five minutes, once.

Repository: https://github.com/emdan310/CET-skills

## The easy way: let Claude do it

Open Claude Code on your computer (the desktop app or the terminal) and paste this:

```
Set me up for CET skills. Clone https://github.com/emdan310/CET-skills.git into ~/.cet-skills, then read ~/.cet-skills/SETUP.md and follow the section "Steps" from the top. Stop and tell me if anything fails.
```

If you'd rather do it yourself, follow the steps below.

## Steps

### 1. Check what you need

You need git, Python 3.9 or newer, and access to the repository.

```bash
git --version
```

```bash
python3 --version
```

On Windows, use `python` wherever this guide says `python3`.

Then check you can reach the private repository:

```bash
git ls-remote https://github.com/emdan310/CET-skills.git HEAD
```

If that prints a line of letters and numbers, you're in. If it asks for a username or says "Repository not found":

- Accept the invitation to the repository. It's in your email or at https://github.com/notifications.
- Sign in to GitHub on this computer. The simplest way is the GitHub CLI: install it from https://cli.github.com, then run `gh auth login` and choose "Login with a web browser".

### 2. Get the repository

Skip this if `~/.cet-skills` already exists.

```bash
git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills
```

### 3. Install the skills

```bash
python3 ~/.cet-skills/sync.py
```

It lists each skill it added. They go into `~/.claude/skills`, where Claude Code reads your personal skills, and apply from your next Claude conversation.

If it says "Needs a look" for a skill, you already have a skill with that name of your own. It was left alone. Tell Emmett if you want the CET one instead.

### 4. Add the weekly scheduled task

In the Claude desktop app, create a new scheduled task:

- **Repeat:** weekly, on Sunday. Any time of day.
- **Where it runs:** on this computer, with access to your files. Not a cloud task: a cloud task can't update the skills on your computer.
- **Prompt:** copy everything in this box.

```
Update my CET skills.

1. If the folder ~/.cet-skills does not exist yet, run:
   git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills
2. Run:
   python3 ~/.cet-skills/sync.py
   (On Windows, use python instead of python3.)
3. Reply in a few lines with what the script printed: which skills were added, updated or removed, and anything listed under "Needs a look". If nothing changed, say so in one line.

If the script fails because this computer can't sign in to GitHub, tell me that and stop. Do not change any skill files yourself, and do not run the script with --force unless I ask.
```

### 5. Check it works

Run the scheduled task once by hand. It should say every skill is unchanged, because step 3 already installed them. Then start a new Claude conversation and ask "what CET skills do you have?".

You're done. From now on, new and updated skills arrive every Sunday. To get them sooner, say "sync my skills" to Claude Code, or run `python3 ~/.cet-skills/sync.py`. To share a skill with the team, say "publish this skill".

## If something goes wrong

| What you see | What to do |
| --- | --- |
| "could not read Username" or "Repository not found" | You aren't signed in to GitHub on this computer, or haven't accepted the invitation. See step 1. |
| `python3: command not found` | On Windows, use `python`. On a Mac, run `xcode-select --install` to get it. |
| "Needs a look: … edited on this computer" | You changed a CET skill yourself, so the new version wasn't installed. To take the new version and drop your change, run `python3 ~/.cet-skills/sync.py --force`. |
| "Needs a look: … your own skill with this name" | You have a personal skill with the same name. Rename yours if you want the CET one. |
| Claude doesn't seem to use a skill | Start a new conversation; skills load at the start of one. Check the skill's folder is in `~/.claude/skills`. |

## For Claude, when following this guide for someone

- Run steps 1 to 3 and 5 yourself, one command at a time, and show the person what each printed.
- For step 4, create the scheduled task yourself only if you have a tool that schedules tasks on this computer. Otherwise give the person the prompt from step 4 and tell them where to add it. Never set it up as a cloud task.
- If step 1 shows the person can't reach the repository, stop there and tell them which fix applies. Don't try other ways to download the skills.
- Don't edit any skill files, and don't use `--force` unless the person asks.
