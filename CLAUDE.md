# CET Skills repository

Shared Claude skills for the CET Sandbox team. Each skill is a folder in `skills/` with a `SKILL.md`. Team members pull them weekly with `sync.py`.

## Adding or updating a skill

When someone hands you a skill (a zip, a folder or pasted text) and asks to add, publish, push or update it, use the publish script rather than editing files by hand:

1. If the skill was pasted or written in the conversation, save it as a folder with a `SKILL.md` first.
2. Get one sentence on what's new or what changed; ask if it wasn't given.
3. Run `python3 publish.py SOURCE --change "..." --dry-run`, show the result, then run it without `--dry-run`. Add `--minor` when the skill now does something new, `--owner NAME` if asked.
4. If it reports something that looks like a password, token or key, stop and tell the person. Never work around that check.

Pushing to `main` is what shares a skill with the team, so a request to publish is a request to push.

## Rules

- Never put passwords, tokens or API keys in a skill. A skill that needs access should say which connector or login the person uses.
- Don't rename a skill's folder: people's computers track skills by folder name.
- Removing a skill's folder removes it from everyone's computer at their next sync. Confirm with the person before deleting one.
- Don't change `sync.py` behaviour for one person's setup; it runs on everyone's computer.
