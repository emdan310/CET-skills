#!/usr/bin/env python3
"""Write a chat-ready report of CET skills added or updated recently.

    python3 report.py            # changes in the last 7 days
    python3 report.py --days 1

Reads this repository's history, so run it in a full clone (not --depth 1).
Prints nothing when nothing changed, so a scheduled run can stay quiet.
Otherwise prints one line saying what changed, then every skill as a
Markdown bullet: the name in bold and a one-line summary.
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import sync  # noqa: E402


def git(*args):
    result = subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def version_at(commit, name):
    if not commit:
        return ""
    text = git("show", f"{commit}:skills/{name}/SKILL.md")
    for line in text.split("\n---", 1)[0].splitlines():
        if line.strip().startswith("version:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def main():
    parser = argparse.ArgumentParser(description="Report CET skills added or updated recently.")
    parser.add_argument("--days", type=int, default=7)
    args = parser.parse_args()

    before = git("rev-list", "-1", f"--before={args.days} days ago", "HEAD")
    skills_dir = HERE / "skills"
    added, updated = [], []
    for folder in sorted(p for p in skills_dir.iterdir() if (p / "SKILL.md").is_file()):
        old, new = version_at(before, folder.name), sync.version_of(folder)
        title = sync.skill_summary(folder)[0]
        if not old:
            added.append(f"{title} ({new})")
        elif old != new:
            updated.append(f"{title} ({old} → {new})")
    if not added and not updated:
        return

    parts = []
    if added:
        parts.append("added " + ", ".join(added))
    if updated:
        parts.append("updated " + ", ".join(updated))
    print("CET skills synced: " + "; ".join(parts) + ".")
    print()
    print("Your CET skills:")
    for folder in sorted((p for p in skills_dir.iterdir() if (p / "SKILL.md").is_file()), key=lambda p: sync.skill_summary(p)[0].lower()):
        title, summary = sync.skill_summary(folder)
        print(f"- **{title}**: {summary}".rstrip(": "))


if __name__ == "__main__":
    main()
