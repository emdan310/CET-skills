---
name: skill-sync
description: Syncs CET Sandbox's shared Claude skills with the CET-skills GitHub repository. Use when the person says "sync my skills", "skill sync", "update my skills", "get the latest CET skills", or asks to publish, push, share, add or update a skill for the CET team.
metadata:
  version: 1.0.0
  owner: Emmett
  change: New skill.
---

# Skill sync

Two jobs: pull the team's newest skills onto this computer, or publish a skill so the whole team gets it. Both run scripts in `~/.cet-skills`. Run them in the terminal; don't copy or edit skill files by hand.

If `~/.cet-skills` doesn't exist, first run:

```bash
git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills
```

On Windows, use `python` wherever this says `python3`.

## Sync: get new and updated skills

```bash
python3 ~/.cet-skills/sync.py
```

Tell the person, in a few lines, what it added, updated and removed, and anything under "Needs a look". If nothing changed, say so in one line. New and updated skills apply from their next conversation, so say that when anything changed.

Only run it with `--force` if the person asks to replace skills they edited themselves.

## Publish: share a new or updated skill with the team

1. Work out which skill. It can be a folder, a `.zip` (for example one downloaded from Claude), or the name of a skill in `~/.claude/skills`. If the person built it in this conversation, save it as a folder with a `SKILL.md` first.
2. Get one sentence saying what's new or what changed. Ask if they didn't say. This sentence is what the team sees.
3. Show them what will happen first:

   ```bash
   python3 ~/.cet-skills/publish.py SOURCE --change "THE SENTENCE" --dry-run
   ```

4. Then publish:

   ```bash
   python3 ~/.cet-skills/publish.py SOURCE --change "THE SENTENCE"
   ```

   Add `--minor` when the skill now does something new rather than a fix. Add `--owner NAME` if the script asks who wrote it.

5. Tell them it was published, with its version, and that the team gets it at their next sync.

If the script reports something that looks like a password, token or key, stop and tell the person. Never work around that check. If it says they can't write to the repository, tell them to ask Emmett for write access.
