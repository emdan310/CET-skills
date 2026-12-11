# CET Skills

CET Sandbox's shared Claude skills. One folder per skill in `skills/`. Everyone on the team pulls the newest versions into their own Claude automatically, once a week.

## How it works

1. Someone adds or updates a skill here and pushes it to `main`.
2. A check runs on GitHub: every skill needs a name, a description and a version, and nothing that looks like a password or key.
3. Every Sunday, a scheduled task in each person's Claude runs `sync.py`, which pulls this repository and installs what changed.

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

## Adding or updating a skill

1. Put the skill in `skills/<name>/SKILL.md`. `<name>` is lowercase words joined by hyphens and matches `name` in the front matter.
2. The front matter needs `name`, `description` and a `metadata` block with at least `version`:

   ```
   ---
   name: meeting-recap
   description: One sentence on what the skill does and when to use it.
   metadata:
     version: 1.0.0
     owner: David
     change: New skill.
   ---
   ```

3. Raise `version` whenever you change a skill, so people can see what they have.
4. Run `python3 check.py`, then push to `main`.

In Claude Code you can just say "add this skill to the CET skills repo" or "update the meeting recap skill"; `CLAUDE.md` tells Claude the steps.

## Setting up a person (one screen-share, once)

The full guide, which a person or their Claude can follow, is [`SETUP.md`](SETUP.md). In short:


1. They accept the invitation to this repository on GitHub.
2. They sign in to GitHub on their computer, so git can read this private repository. Installing the GitHub CLI and running `gh auth login` is the simplest way; GitHub Desktop also works.
3. Run the first sync by hand and check it works:

   ```bash
   git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills
   ```

   ```bash
   python3 ~/.cet-skills/sync.py
   ```

4. Add the weekly scheduled task from `SCHEDULED_TASK.md` in Claude on their computer.

They need git and Python 3.9 or newer, which macOS usually has already.

## Two-person test (Emmett and David)

1. Emmett invites David to this repository.
2. Both do the setup above.
3. David changes a skill, raises its version and pushes.
4. Emmett runs the scheduled task (or `python3 ~/.cet-skills/sync.py`). It should list exactly that skill as updated and the rest as unchanged.
5. In a new Claude conversation, Emmett checks the skill behaves the new way.

## Known limits

- Skills land where Claude Code reads them. Claude in the browser doesn't read files on the computer, so it won't see these skills; there, a skill can only be uploaded by hand under Customize › Skills.
- Whether Cowork and the rest of the desktop app read `~/.claude/skills` hasn't been confirmed yet. Check it during the two-person test.
- Updates arrive weekly. To get one sooner, run `python3 ~/.cet-skills/sync.py` any time.
