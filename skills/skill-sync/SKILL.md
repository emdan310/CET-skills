---
name: skill-sync
description: Syncs CET Sandbox's shared Claude skills with the CET-skills GitHub repository. Use when the person says "sync my skills", "skill sync", "update my skills", "get the latest CET skills", or asks to publish, push, share, add or update a skill for the CET team.
metadata:
  version: 1.1.0
  owner: Emmett
  change: Replies in one line.
---

# Skill sync

Two jobs: get the team's newest skills, or publish a skill so the whole team gets it. Both run scripts in `~/.cet-skills` in the terminal. Don't copy or edit skill files by hand. On Windows, use `python` wherever this says `python3`.

## How to reply

Reply in one line, in plain words. No steps, no lists, no file paths, no command output. Examples:

- "You're up to date."
- "Synced: added quick-tldr, updated meeting-recap. They work from your next conversation."
- "Published meeting-recap 1.0.2. The team gets it at their next sync."
- "That didn't work: this computer isn't signed in to GitHub. Run gh auth login, then try again."

Only add a second line when the script printed "Needs a look", and then say it plainly in one sentence.

## Sync

If `~/.cet-skills` doesn't exist, the person isn't set up yet: run `git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills && ~/.cet-skills/install.sh` and reply with its last line.

Otherwise run `python3 ~/.cet-skills/sync.py` and turn its first line into your one-line reply. Only use `--force` if the person asks to replace skills they edited themselves.

## Publish

1. Work out which skill: a folder, a `.zip`, or the name of a skill in `~/.claude/skills`. If it was written in this conversation, save it as a folder with a `SKILL.md` first.
2. You need one sentence on what's new or what changed. If the person didn't say, ask for just that, in one short question.
3. Run `python3 ~/.cet-skills/publish.py SOURCE --change "THE SENTENCE" --dry-run`. If it's ready, run it again without `--dry-run`. Add `--minor` when the skill now does something new, and `--owner NAME` if the script asks who wrote it.
4. Reply with the script's last line, in one sentence.

If the script reports something that looks like a password, token or key, don't publish: reply in one line saying which file has it and that it needs to be removed first. Never work around that check. If it says they can't write to the repository, reply that they need write access from Emmett.
