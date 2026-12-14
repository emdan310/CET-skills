#!/usr/bin/env python3
"""Check every skill before it is shared with the team.

    python3 check.py

Each folder in skills/ must have a SKILL.md whose front matter has a name that
matches the folder, a description, and metadata with a version (like 1.2.3).
Anything that looks like a password, token or key fails the check. Runs on
every push through .github/workflows/check.yml.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE / "skills"
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SECRETS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("password or token", re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"]?[^\s'\"]{8,}")),
]


def front_matter(text):
    """Return (top-level fields, metadata fields) from a SKILL.md."""
    if not text.startswith("---"):
        raise ValueError("SKILL.md must start with a '---' front matter block")
    parts = text.split("\n---", 1)
    if len(parts) != 2:
        raise ValueError("front matter block is not closed with '---'")
    fields, meta, in_meta = {}, {}, False
    for raw in parts[0].splitlines()[1:]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
            raise ValueError(f"cannot read front matter line: {raw!r}")
        key, value = (s.strip() for s in raw.split(":", 1))
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if raw[0] in " \t":
            if in_meta:
                meta[key] = value
        else:
            in_meta = key == "metadata" and value == ""
            if not in_meta:
                fields[key] = value
    return fields, meta


def check_skill(folder):
    problems = []
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return [f"{folder.name}: no SKILL.md"]
    try:
        fields, meta = front_matter(skill_md.read_text(encoding="utf-8"))
    except ValueError as error:
        return [f"{folder.name}: {error}"]
    if not SLUG.match(folder.name):
        problems.append(f"{folder.name}: folder name must be lowercase words joined by hyphens")
    if fields.get("name") != folder.name:
        problems.append(f"{folder.name}: 'name' must be {folder.name!r}, found {fields.get('name')!r}")
    if not fields.get("description"):
        problems.append(f"{folder.name}: missing 'description'")
    if not SEMVER.match(meta.get("version", "")):
        problems.append(f"{folder.name}: metadata 'version' must look like 1.2.3")
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, 1):
            for label, pattern in SECRETS:
                if pattern.search(line):
                    problems.append(f"{path.relative_to(folder.parent)}:{number} looks like a {label}")
    return problems


def main():
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith("."))
    problems = [p for folder in folders for p in check_skill(folder)]
    if problems:
        print("Skills check failed:")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)
    print(f"All {len(folders)} skills passed.")


if __name__ == "__main__":
    main()
