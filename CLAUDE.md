# CET Skills repository

Shared Claude skills for the CET Sandbox team. Each skill is a folder in `skills/` with a `SKILL.md`. Team members pull them weekly with `sync.py`.

## Adding a skill

When someone hands you a skill (a zip, a folder or pasted text) and asks to add it, publish it or push it:

1. Put it in `skills/<name>/`, where `<name>` is lowercase words joined by hyphens and equals `name` in the front matter. Keep any extra files it came with.
2. Make sure the front matter has `name`, `description` and a `metadata` block with `version` (`1.0.0` for a new skill), `owner` (the author's first name; ask if unknown) and `change` (one short sentence). Leave the skill's own instructions below the front matter unchanged.
3. Run `python3 check.py` and fix what it reports. If it flags something that looks like a password, token or key, stop and tell the person. Never work around that check.
4. Commit and push to `main`. Pushing is what shares it with the team, so a request to add or publish a skill is a request to push.

## Updating a skill

Same steps. Raise `version` every time the files change (last number for a small fix, middle number when the skill does something new) and rewrite `change` to say what changed this time.

## Rules

- Never put passwords, tokens or API keys in a skill. A skill that needs access should say which connector or login the person uses.
- Don't rename a skill's folder: people's computers track skills by folder name.
- Removing a skill's folder removes it from everyone's computer at their next sync. Confirm with the person before deleting one.
- Don't change `sync.py` behaviour for one person's setup; it runs on everyone's computer.
