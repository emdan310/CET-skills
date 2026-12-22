---
name: skill-sync
description: Syncs CET Sandbox's shared Claude skills with the CET-skills GitHub repository. Use when the person says "sync my skills", "skill sync", "update my skills", "get the latest CET skills", or asks to publish, push, share, add or update a skill for the CET team.
metadata:
  title: Skill sync
  version: 1.2.3
  owner: Emmett
  change: Replies now show when the skills update each week and put the skill list under a 'Your available CET skills' heading.
---

# Skill sync

Two jobs: get the team's newest skills, or publish a skill so the whole team gets it. Both run scripts in `~/.cet-skills` in the terminal. Don't copy or edit skill files by hand. On Windows, use `python` wherever this says `python3`.

## How to reply

Start with one line in plain words saying what happened. No steps, no file paths, no command output. Examples:

- "You're connected and syncing. Your skills update automatically every Sunday at 10:00."
- "You're up to date."
- "Synced: added quick-tldr, updated meeting-recap. They work from your next conversation."
- "Published meeting-recap 1.0.2. The team gets it at their next sync."
- "That didn't work: this computer isn't signed in to GitHub. Run gh auth login, then try again."

After a setup, the first line also says when the skills update, from what setup printed: "every Sunday" (the default) or "every day" (with `--daily`), at 10:00.

If the script printed "Needs a look", add one plain sentence about it.

After a sync or a setup that worked, finish with every skill available, from the "Your CET skills" lines the script printed. Put the heading "### Your available CET skills" above the list, then one bullet each, the name in bold, then its one-line summary. For example:

### Your available CET skills

- **Meeting recap**: Turns raw meeting notes or a transcript into a short recap with decisions, action items and open questions.
- **Quick TL;DR**: Turns any long text into a three-line TL;DR.

After a publish, or when something didn't work, don't add the list.

## Sync

If `~/.cet-skills` doesn't exist, the person isn't set up yet. If `gh auth status` says they aren't signed in to GitHub, run `gh auth login --web -h github.com -p https` in the background, give them the one-time code and link, and wait for it to finish. Then run `gh repo clone emdan310/CET-skills ~/.cet-skills && ~/.cet-skills/install.sh` and reply as described above, starting with "You're connected and syncing".

Otherwise run `python3 ~/.cet-skills/sync.py` and reply as described above. Only use `--force` if the person asks to replace skills they edited themselves.

## Publish

1. Work out which skill: a folder, a `.zip`, or the name of a skill in `~/.claude/skills`. If it was written in this conversation, save it as a folder with a `SKILL.md` first.
2. You need one sentence on what's new or what changed. If the person didn't say, ask for just that, in one short question.
3. Run `python3 ~/.cet-skills/publish.py SOURCE --change "THE SENTENCE" --dry-run`. If it's ready, run it again without `--dry-run`. Add `--minor` when the skill now does something new, and `--owner NAME` if the script asks who wrote it.
4. Reply with the script's last line, in one sentence.

If the script reports something that looks like a password, token or key, don't publish: reply in one line saying which file has it and that it needs to be removed first. Never work around that check. If it says they can't write to the repository, reply that they need write access from Emmett.
