#!/usr/bin/env python3
"""Publish a skill to the team: add a new one or update an existing one.

    python3 ~/.cet-skills/publish.py SOURCE --change "What changed, in one sentence."

SOURCE is any of:
  - a skill folder (with SKILL.md in it)
  - a .zip of a skill, such as one downloaded from Claude
  - the name of a skill in ~/.claude/skills

It copies the skill into the shared repository, sets its version (1.0.0 for a
new skill, the next number for an update), records the owner and the change,
runs the same check GitHub runs, then commits and pushes. Everyone gets it at
their next sync. Your own copy is updated to match what was published.

Options:
  --change TEXT   required: one sentence saying what is new or what changed
  --owner NAME    who wrote it (default: kept from the skill, else your git name)
  --minor         raise the middle number (the skill does something new),
                  instead of the last number (a fix)
  --dry-run       show what would be published, change nothing
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check  # noqa: E402
import sync  # noqa: E402

SLUG = re.compile(r"[^a-z0-9]+")


def split_skill_md(text):
    """Return (front matter lines, body) of a SKILL.md."""
    if not text.startswith("---"):
        raise ValueError("SKILL.md must start with a '---' front matter block")
    head, sep, body = text[3:].partition("\n---")
    if not sep:
        raise ValueError("SKILL.md front matter is not closed with '---'")
    return head.strip("\n").splitlines(), body


def read_metadata(lines):
    """Return (lines without the metadata block, metadata as an ordered dict)."""
    kept, meta, in_meta = [], {}, False
    for line in lines:
        if in_meta and (line.startswith((" ", "\t")) or not line.strip()):
            if ":" in line:
                key, value = (s.strip() for s in line.split(":", 1))
                meta[key] = value.strip("\"'")
            continue
        in_meta = line.rstrip() == "metadata:"
        if not in_meta:
            kept.append(line)
    return kept, meta


def one_line(value):
    return " ".join(str(value).split())


def write_skill_md(path, lines, meta, body):
    block = ["metadata:"] + [f"  {key}: {one_line(value)}" for key, value in meta.items()]
    path.write_text("---\n" + "\n".join(lines + block) + "\n---" + body, encoding="utf-8")


def top_level(lines, key):
    for line in lines:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def bump(version, minor):
    parts = [int(p) for p in version.split(".")]
    if minor:
        return f"{parts[0]}.{parts[1] + 1}.0"
    return f"{parts[0]}.{parts[1]}.{parts[2] + 1}"


def newer(a, b):
    return tuple(int(p) for p in a.split(".")) > tuple(int(p) for p in b.split("."))


def content_fingerprint(folder):
    """Fingerprint of a skill ignoring its metadata block, to spot "nothing changed"."""
    lines, body = split_skill_md((folder / "SKILL.md").read_text(encoding="utf-8"))
    kept, _ = read_metadata(lines)
    parts = ["\n".join(kept), body]
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != "SKILL.md"):
        rel = path.relative_to(folder).as_posix()
        if not any(s.startswith(".") for s in rel.split("/")):
            parts.append(rel + "\0" + path.read_bytes().decode("latin-1"))
    return "\0".join(parts)


def find_source(source, workdir):
    """Return the folder holding SKILL.md for a folder, a zip, or a skill name."""
    path = Path(source).expanduser()
    if not path.exists():
        candidate = sync.HOME / ".claude" / "skills" / source
        if candidate.is_dir():
            path = candidate
        else:
            raise RuntimeError(f"can't find {source!r}: give a skill folder, a .zip, or a skill name in ~/.claude/skills")
    if path.is_file() and path.suffix.lower() == ".zip":
        unpacked = workdir / "unzipped"
        with zipfile.ZipFile(path) as archive:
            for member in archive.namelist():
                target = (unpacked / member).resolve()
                if not str(target).startswith(str(unpacked.resolve())):
                    raise RuntimeError("the zip contains unsafe file paths")
            archive.extractall(unpacked)
        path = unpacked
    if path.is_file() and path.name == "SKILL.md":
        path = path.parent
    if not path.is_dir():
        raise RuntimeError(f"{source!r} is not a skill folder or a .zip")
    found = sorted(path.rglob("SKILL.md"), key=lambda p: len(p.parts))
    found = [p for p in found if "__MACOSX" not in p.parts]
    if not found:
        raise RuntimeError(f"no SKILL.md found in {source!r}")
    return found[0].parent


def git_name(repo_dir):
    try:
        return sync.run_git(["config", "user.name"], cwd=repo_dir)
    except RuntimeError:
        return ""


def main():
    parser = argparse.ArgumentParser(description="Publish a skill to the CET skills repository.")
    parser.add_argument("source")
    parser.add_argument("--change", required=True)
    parser.add_argument("--owner", default="")
    parser.add_argument("--minor", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--repo-url", default=os.environ.get("CET_SKILLS_REPO", sync.DEFAULT_REPO_URL))
    parser.add_argument("--repo-dir", default=os.environ.get("CET_SKILLS_DIR", str(sync.HOME / ".cet-skills")))
    parser.add_argument("--target", default=os.environ.get("CET_SKILLS_TARGET", str(sync.HOME / ".claude" / "skills")))
    args = parser.parse_args()
    repo_dir, target_dir = Path(args.repo_dir).expanduser(), Path(args.target).expanduser()

    with tempfile.TemporaryDirectory() as tmp:
        try:
            source = find_source(args.source, Path(tmp))
            lines, body = split_skill_md((source / "SKILL.md").read_text(encoding="utf-8"))
            lines, meta = read_metadata(lines)
            name = SLUG.sub("-", (top_level(lines, "name") or source.name).lower()).strip("-")
            if not name:
                raise RuntimeError("the skill has no name")
            if not top_level(lines, "description"):
                raise RuntimeError("the skill has no description in its SKILL.md front matter; add one line saying what it does and when to use it")
            lines = [f"name: {name}" if l.startswith("name:") else l for l in lines]
            if not any(l.startswith("name:") for l in lines):
                lines.insert(0, f"name: {name}")

            sync.update_repo(repo_dir, args.repo_url)
            dest = repo_dir / "skills" / name
            existing = sync.version_of(dest) if dest.exists() else ""

            staged = Path(tmp) / "staged" / name
            shutil.copytree(source, staged, ignore=shutil.ignore_patterns(".*", "__MACOSX"))
            if existing and content_fingerprint(staged) == content_fingerprint(dest):
                print(f"Nothing to publish: {name} is the same as the published {existing}.")
                return
            own = meta.get("version", "")
            if not existing:
                version = own if re.fullmatch(r"\d+\.\d+\.\d+", own) else "1.0.0"
            elif re.fullmatch(r"\d+\.\d+\.\d+", own) and newer(own, existing):
                version = own
            else:
                version = bump(existing, args.minor)
            owner = args.owner or meta.get("owner") or (git_name(repo_dir).split() or [""])[0]
            if not owner:
                raise RuntimeError("say who wrote the skill with --owner NAME")
            meta.setdefault("title", name.replace("-", " ").capitalize())
            meta.update({"version": version, "owner": owner, "change": args.change})
            if "updated" in meta:
                meta["updated"] = date.today().isoformat()
            write_skill_md(staged / "SKILL.md", lines, meta, body)

            problems = check.check_skill(staged)
            if problems:
                print("Not published. Fix these first:")
                for problem in problems:
                    print(f"  - {problem}")
                sys.exit(1)

            action = f"Updated {name} {existing} -> {version}" if existing else f"Added {name} {version}"
            if args.dry_run:
                print(f"Ready to publish {name} {version} ({'update from ' + existing if existing else 'new skill'}): {args.change}")
                return

            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(staged, dest)
            sync.run_git(["add", "-A", "skills/" + name], cwd=repo_dir)
            identity = []
            if not git_name(repo_dir):
                identity = ["-c", f"user.name={owner}", "-c", f"user.email={owner.lower()}@users.noreply.github.com"]
            sync.run_git([*identity, "commit", "-m", f"{action}: {args.change}"], cwd=repo_dir)
            try:
                sync.run_git(["push", "origin", "HEAD:main"], cwd=repo_dir)
            except RuntimeError:
                sync.run_git(["fetch", "--depth", "20", "origin", "main"], cwd=repo_dir)
                sync.run_git(["rebase", "FETCH_HEAD"], cwd=repo_dir)
                sync.run_git(["push", "origin", "HEAD:main"], cwd=repo_dir)
            sync.adopt(repo_dir, target_dir, name)
        except (RuntimeError, ValueError, OSError, zipfile.BadZipFile) as error:
            print(f"Not published: {str(error).splitlines()[-1]}")
            if "403" in str(error) or "denied" in str(error).lower():
                print("Your GitHub account can read the repository but not write to it. Ask Emmett for write access.")
            sys.exit(1)

    print(f"Published {name} {version}. The team gets it at their next sync.")


if __name__ == "__main__":
    main()
