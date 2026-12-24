---
name: skill-sync
description: Syncs CET Sandbox's shared Claude skills with the CET-skills GitHub repository. Use when the person says "sync my skills", "skill sync", "update my skills", "get the latest CET skills", asks to publish, push, share, add or update a skill for the CET team, or asks to roll back or undo a skill update.
metadata:
  title: Skill sync
  version: 1.3.0
  owner: Emmett
  change: Adds rolling back a skill, and keeps replies quiet and short with bold signposts.
---

# Skill sync

Three jobs: get the team's newest skills, publish a skill so the whole team gets it, or roll a skill back. All run scripts in `~/.cet-skills` in the terminal. Don't copy or edit skill files by hand. On Windows, use `python` wherever this says `python3`.

## How to reply

Keep the chat clean and easy to scan:

- **Work silently.** No progress updates, no "now running…", no explaining what you checked.
- **One short line for the result, starting with a bold signpost.** No steps, file paths, commands or output.
- If the script printed "Needs a look", add one plain sentence about it.

Examples:

- "**You're connected and syncing.** Your skills update automatically every Sunday at 10:00."
- "**You're up to date.**"
- "**Synced:** added Quick TL;DR, updated Meeting recap. They work from your next conversation."
- "**Published:** Meeting recap 1.0.2. The team gets it at their next sync."
- "**Rolled back:** Quick TL;DR is back to 1.0.0. The team gets it at their next sync."
- "**That didn't work:** this computer isn't signed in to GitHub. Say "sync my skills" again after signing in."

After a setup, the first line says when the skills update, from what setup printed: "every Sunday" (the default) or "every day" (with `--daily`), at 10:00.

After a sync or a setup that worked, finish with every skill available, from the "Your CET skills" lines the script printed, under the heading "### Your available CET skills": one bullet each, the name in bold, then its one-line summary. For example:

### Your available CET skills

- **Meeting recap**: Turns raw meeting notes or a transcript into a short recap with decisions, action items and open questions.
- **Quick TL;DR**: Turns any long text into a three-line TL;DR.

After a publish, a rollback, or when something didn't work, don't add the list.

## Sync

If `~/.cet-skills` doesn't exist, the person isn't set up yet. If `gh auth status` says they aren't signed in to GitHub, run `gh auth login --web -h github.com -p https` in the background, open https://github.com/login/device for them, and say only: "**Sign in to GitHub:** on the page that just opened, paste the code **XXXX-XXXX**, then click **Continue** and **Authorize**." Wait for it to finish. Then run `gh repo clone emdan310/CET-skills ~/.cet-skills && ~/.cet-skills/install.sh` and reply as described above.

Otherwise run `python3 ~/.cet-skills/sync.py` and reply as described above. Only use `--force` if the person asks to replace skills they edited themselves.

## Publish

1. Work out which skill: a folder, a `.zip`, or the name of a skill in `~/.claude/skills`. If it was written in this conversation, save it as a folder with a `SKILL.md` first.
2. You need one sentence on what's new or what changed. If the person didn't say, ask for just that, in one short question.
3. Run `python3 ~/.cet-skills/publish.py SOURCE --change "THE SENTENCE" --dry-run`. If it's ready, run it again without `--dry-run`. Add `--minor` when the skill now does something new, and `--owner NAME` if the script asks who wrote it.
4. Reply with the result in one line, as above.

If the script reports something that looks like a password, token or key, don't publish: reply in one line saying which file has it and that it needs to be removed first. Never work around that check. If it says they can't write to the repository, reply that they need write access from Emmett.

## Roll back

Use this when the person says a skill update is broken, or asks to roll back, undo or go back to an earlier version of a skill. It publishes the earlier version again as a new version number, so the whole team gets it at their next sync. It also brings back a skill that was removed.

1. Work out which skill. If they named a version, use `--to VERSION`. If they're unsure which version, run `python3 ~/.cet-skills/rollback.py SKILL --list` and offer the versions in one short question.
2. Run `python3 ~/.cet-skills/rollback.py SKILL --dry-run`, then again without `--dry-run`. Add `--reason "..."` if they said why.
3. Reply with the result in one line, as above. Anyone who wants it right away can say "sync my skills".

Rolling back needs write access, like publishing.
