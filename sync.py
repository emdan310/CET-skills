#!/usr/bin/env python3
"""Pull the newest CET skills into this computer's Claude.

    python3 sync.py            # update the repo copy, then install what changed
    python3 sync.py --dry-run  # show what would change, change nothing

It keeps a copy of the cet-skills repository in ~/.cet-skills, pulls the latest
from GitHub, and copies each skill into ~/.claude/skills, where Claude Code
reads personal skills. It only touches skills that came from this repository:

- new skill in the repo         -> installed
- skill with changed files      -> replaced with the new version
- skill with no changes         -> left alone
- skill removed from the repo   -> removed from this computer
- a skill you edited yourself   -> left alone and reported (use --force to replace)
- your own skill with the same name as a CET skill -> left alone and reported

What it installed is recorded in ~/.claude/skills/.cet-skills.json.
Python 3.9+ and git, no other installs. Works on macOS, Windows and Linux.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_REPO_URL = "https://github.com/emdan310/CET-skills.git"
HOME = Path.home()
MANIFEST_NAME = ".cet-skills.json"


def run_git(args, cwd=None):
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {message}")
    return result.stdout.strip()


def update_repo(repo_dir, repo_url):
    """Clone the repository, or bring the existing copy up to date. Returns the commit."""
    if not (repo_dir / ".git").is_dir():
        if repo_dir.exists() and any(repo_dir.iterdir()):
            raise RuntimeError(f"{repo_dir} exists but is not a copy of the skills repository")
        run_git(["clone", "--depth", "1", repo_url, str(repo_dir)])
    else:
        run_git(["fetch", "--depth", "1", "origin", "HEAD"], cwd=repo_dir)
        run_git(["reset", "--hard", "FETCH_HEAD"], cwd=repo_dir)
    return run_git(["rev-parse", "--short", "HEAD"], cwd=repo_dir)


def folder_hash(folder):
    """A fingerprint of every file in a skill folder, so unchanged skills are left alone."""
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        relative = path.relative_to(folder).as_posix()
        if any(part.startswith(".") for part in relative.split("/")):
            continue
        digest.update(relative.encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def version_of(folder):
    try:
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    for line in text.split("\n---", 1)[0].splitlines():
        if line.strip().startswith("version:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def install(source, target):
    """Replace target with a copy of source without leaving a half-copied folder behind."""
    staging = Path(tempfile.mkdtemp(prefix=".cet-", dir=target.parent))
    try:
        copy = staging / source.name
        shutil.copytree(source, copy, ignore=shutil.ignore_patterns(".*"))
        if target.exists():
            old = staging / (source.name + ".old")
            target.rename(old)
        copy.rename(target)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def adopt(repo_dir, target_dir, name):
    """Install one skill from the repo copy and record it, replacing whatever is there.

    Used after publishing, so the publisher's own copy matches what was pushed.
    """
    source = repo_dir / "skills" / name
    target_dir.mkdir(parents=True, exist_ok=True)
    install(source, target_dir / name)
    manifest_path = target_dir / MANIFEST_NAME
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifest = {}
    manifest.setdefault("skills", {})[name] = {"version": version_of(source), "hash": folder_hash(source)}
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sync(repo_dir, target_dir, dry_run=False, force=False):
    source_dir = repo_dir / "skills"
    if not source_dir.is_dir():
        raise RuntimeError(f"no skills folder in {repo_dir}")
    target_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = target_dir / MANIFEST_NAME
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifest = {}
    managed = manifest.get("skills", {})

    report = {"added": [], "updated": [], "unchanged": [], "removed": [], "skipped": []}
    new_managed = {}
    repo_skills = sorted(p for p in source_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())

    for source in repo_skills:
        name = source.name
        target = target_dir / name
        new_hash, new_version = folder_hash(source), version_of(source)
        record = managed.get(name)
        if not target.exists():
            report["added"].append(f"{name} {new_version}".strip())
        elif record is None:
            report["skipped"].append(f"{name}: you already have your own skill with this name, so it was left alone")
            continue
        else:
            current = folder_hash(target)
            if current == new_hash:
                report["unchanged"].append(name)
                new_managed[name] = {"version": new_version, "hash": new_hash}
                continue
            if current != record.get("hash") and not force:
                report["skipped"].append(f"{name}: edited on this computer, so the new version {new_version} was not installed")
                new_managed[name] = record
                continue
            report["updated"].append(f"{name} {record.get('version', '?')} -> {new_version}")
        if not dry_run:
            install(source, target)
        new_managed[name] = {"version": new_version, "hash": new_hash}

    repo_names = {p.name for p in repo_skills}
    for name, record in managed.items():
        if name in repo_names:
            continue
        target = target_dir / name
        if target.exists() and folder_hash(target) != record.get("hash") and not force:
            report["skipped"].append(f"{name}: removed from the repository but edited on this computer, so it was kept")
            continue
        report["removed"].append(name)
        if not dry_run and target.exists():
            shutil.rmtree(target)

    if not dry_run:
        manifest_path.write_text(json.dumps({"skills": new_managed}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description="Pull the newest CET skills into this computer's Claude.")
    parser.add_argument("--repo-url", default=os.environ.get("CET_SKILLS_REPO", DEFAULT_REPO_URL))
    parser.add_argument("--repo-dir", default=os.environ.get("CET_SKILLS_DIR", str(HOME / ".cet-skills")))
    parser.add_argument("--target", default=os.environ.get("CET_SKILLS_TARGET", str(HOME / ".claude" / "skills")))
    parser.add_argument("--no-pull", action="store_true", help="use the repo copy as it is, without contacting GitHub")
    parser.add_argument("--dry-run", action="store_true", help="show what would change without changing anything")
    parser.add_argument("--force", action="store_true", help="also replace CET skills you edited on this computer")
    args = parser.parse_args()

    repo_dir, target_dir = Path(args.repo_dir).expanduser(), Path(args.target).expanduser()
    try:
        commit = "local copy" if args.no_pull else update_repo(repo_dir, args.repo_url)
        report = sync(repo_dir, target_dir, dry_run=args.dry_run, force=args.force)
    except (RuntimeError, OSError) as error:
        print(f"CET skills sync failed: {error}")
        if "Authentication" in str(error) or "could not read Username" in str(error) or "not found" in str(error):
            print("This computer can't reach the private repository. Sign in to GitHub on this computer, then run it again.")
        sys.exit(1)

    prefix = "Dry run, nothing changed. " if args.dry_run else ""
    print(f"{prefix}CET skills synced from {commit} into {target_dir}")
    labels = [("added", "Added"), ("updated", "Updated"), ("removed", "Removed"), ("skipped", "Needs a look")]
    for key, label in labels:
        for item in report[key]:
            print(f"  {label}: {item}")
    print(f"  Unchanged: {len(report['unchanged'])}")
    if report["added"] or report["updated"] or report["removed"]:
        print("New and updated skills apply from your next Claude conversation.")


if __name__ == "__main__":
    main()
