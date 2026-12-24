# CET Skills

CET Sandbox's shared Claude skills. One folder per skill in `skills/`. Everyone on the team pulls the newest versions into their own Claude automatically, once a week.

## How it works

1. Someone adds or updates a skill here and pushes it to `main`.
2. A check runs on GitHub: every skill needs a name, a description and a version, and nothing that looks like a password or key. It also checks that the scripts still run, since they run on everyone's computer.
3. Every Sunday, each person's computer pulls this repository with git, then runs `sync.py`, which installs what changed and shows a notification if anything did. Pulling first means that if a broken `sync.py` is ever pushed, the fix pushed after it still arrives at the next run.
4. In whatever Claude Code chat they have open, new or ongoing, Claude's next reply starts with what's new and the full list of skills (`news.py`, a Claude Code hook that the installer adds for new conversations and for each message). Each update is announced once.

`report.py` prints the same kind of update from the repository's history (`--days 7` by default), for a scheduled Claude task that posts weekly into one ongoing chat.

`sync.py` only touches skills that came from here:

| Situation | What happens |
| --- | --- |
| New skill | Installed |
| Skill whose files changed | Replaced with the new version |
| Skill with no changes | Left alone |
| Skill removed from here | Removed from the person's computer |
| CET skill the person edited on their own computer | Left alone and reported |
| The person's own skill with the same name as a CET skill | Left alone and reported |

Skills are installed into `~/.claude/skills`, where Claude Code reads personal skills.

## Syncing, publishing and rolling back: one phrase each

Once a person is set up, the `skill-sync` skill is installed in their Claude, so in Claude Code they can just say:

- **"Sync my skills"** to get every new and updated skill now, instead of waiting for Sunday.
- **"Publish this skill"** (or "push my sponsor outreach skill to the team") to share a new skill or an update. Claude asks for one sentence on what changed, shows what it will do, then publishes. Publishing needs write access to this repository.
- **"Roll back quick-tldr"** (or "the new meeting recap is broken, undo it") to go back to the previous version for the whole team. Needs write access too.

Behind those phrases are three scripts, which also work on their own:

```bash
python3 ~/.cet-skills/sync.py
```

```bash
python3 ~/.cet-skills/publish.py SKILL --change "What changed, in one sentence."
```

`SKILL` can be a skill folder, a `.zip` downloaded from Claude, or the name of a skill in `~/.claude/skills`. The publish script sets the version (1.0.0 for a new skill, the next number for an update; `--minor` for a bigger change), records the owner and the change, runs the same check GitHub runs, pushes, and updates the publisher's own copy. If nothing in the skill changed, it publishes nothing.

```bash
python3 ~/.cet-skills/rollback.py SKILL            # back to the version before the current one
python3 ~/.cet-skills/rollback.py SKILL --list     # see the published versions
python3 ~/.cet-skills/rollback.py SKILL --to 1.0.0
```

A rollback never rewrites history: it publishes the earlier version's files again as the next version number, through the publish script, so the same check runs and everyone's next sync installs it. It also restores a skill that was removed.

## Editing skills by hand

You can also edit `skills/<name>/SKILL.md` here directly. The front matter needs `name` (matching the folder), `description`, and `metadata` with `version`, `owner` and `change`. Raise `version` on every change, run `python3 check.py`, and push to `main`.

## Setting up a person

1. Invite them to this repository (Settings › Collaborators), so they can publish skills. Claude accepts the invitation for them during setup.
2. Send them [`cet-skills-setup.md`](cet-skills-setup.md) with one line: "On your computer, open the Claude desktop app, go to the Code tab, drop this file in, type set me up and press send." They don't need to read the file, but they do need to type "set me up": Claude won't act on instructions that arrive only inside a file. Claude walks them through anything missing (the GitHub CLI, Apple's developer tools), signs them in to GitHub (they approve a code in their browser the first time), installs the skills, and schedules the sync on the computer itself, every Sunday at 10:00 or at next wake.
3. Claude replies "You're connected and syncing" with when the skills update and every skill they now have, or one line saying what to fix.

`SETUP.md` also has a one-line Terminal version and the Windows steps.

## Two-person test (Emmett and David)

1. Emmett invites David to this repository.
2. Both do the setup above.
3. David changes a skill, raises its version and pushes.
4. Emmett says "sync my skills" to Claude Code (or runs `python3 ~/.cet-skills/sync.py`). It should say it updated exactly that skill.
5. In a new Claude conversation, Emmett checks the skill behaves the new way.

## Known limits

- Skills land where Claude Code reads them. Claude in the browser doesn't read files on the computer, so it won't see these skills; there, a skill can only be uploaded by hand under Customize › Skills.
- Whether Cowork and the rest of the desktop app read `~/.claude/skills` hasn't been confirmed yet. Check it during the two-person test.
- Updates arrive weekly. To get one sooner, run `python3 ~/.cet-skills/sync.py` any time.
- The weekly job's settings live on each computer, written by `install.sh`. A computer set up before 23 December 2026 has the older job, which doesn't pull before syncing, until `~/.cet-skills/install.sh` runs again on it. Running it again is safe.
