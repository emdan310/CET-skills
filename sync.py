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
NEWS_NAME = "news.json"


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


def skill_summary(folder):
    """Return (display name, first sentence of the description) for an installed skill."""
    try:
        head = (folder / "SKILL.md").read_text(encoding="utf-8").split("\n---", 1)[0]
    except OSError:
        return folder.name, ""
    fields = {}
    for line in head.splitlines():
        if ":" in line:
            key, value = (s.strip() for s in line.split(":", 1))
            fields.setdefault(key, value.strip("\"'"))
    title = fields.get("title") or folder.name.replace("-", " ").capitalize()
    description = fields.get("description", "")
    first = description.split(". ")[0].rstrip(".")
    return title, (first + ".") if first else ""


def available_skills(target_dir):
    """Every CET skill installed on this computer, as (name, summary), sorted by name."""
    try:
        managed = json.loads((target_dir / MANIFEST_NAME).read_text(encoding="utf-8")).get("skills", {})
    except (OSError, ValueError):
        return []
    found = [skill_summary(target_dir / name) for name in managed if (target_dir / name / "SKILL.md").is_file()]
    return sorted(found, key=lambda item: item[0].lower())


def record_news(repo_dir, report):
    """Remember what changed so the next Claude Code conversation can announce it (see news.py)."""
    names = {key: [item.split()[0].rstrip(":") for item in report[key]] for key in ("added", "updated")}
    if not names["added"] and not names["updated"]:
        return
    path = repo_dir / NEWS_NAME
    try:
        news = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        news = {}
    for key, items in names.items():
        merged = news.get(key, [])
        merged += [name for name in items if name not in merged]
        news[key] = merged
    news["updated"] = [name for name in news.get("updated", []) if name not in news.get("added", [])]
    try:
        path.write_text(json.dumps(news, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass


def summary_line(report, dry_run=False):
    """One line saying what happened, for people and for Claude to repeat."""
    total = len(report["added"]) + len(report["updated"]) + len(report["unchanged"])
    parts = []
    if report["added"]:
        parts.append("added " + ", ".join(i.split()[0] for i in report["added"]))
    if report["updated"]:
        parts.append("updated " + ", ".join(i.split()[0] for i in report["updated"]))
    if report["removed"]:
        parts.append("removed " + ", ".join(report["removed"]))
    if dry_run:
        return ("Would have " + "; ".join(parts) + ".") if parts else f"Nothing to change ({total} skills)."
    if not parts:
        return f"Your CET skills are up to date ({total} skills)."
    return "Synced: " + "; ".join(parts) + ". New versions apply from your next conversation."


def notify(title, message):
    """Best-effort desktop notification; silently does nothing where it can't."""
    try:
        if sys.platform == "darwin":
            script = f"display notification {json.dumps(message)} with title {json.dumps(title)}"
            subprocess.run(["osascript", "-e", script], capture_output=True, timeout=10)
        elif shutil.which("notify-send"):
            subprocess.run(["notify-send", title, message], capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        pass


def main():
    parser = argparse.ArgumentParser(description="Pull the newest CET skills into this computer's Claude.")
    parser.add_argument("--repo-url", default=os.environ.get("CET_SKILLS_REPO", DEFAULT_REPO_URL))
    parser.add_argument("--repo-dir", default=os.environ.get("CET_SKILLS_DIR", str(HOME / ".cet-skills")))
    parser.add_argument("--target", default=os.environ.get("CET_SKILLS_TARGET", str(HOME / ".claude" / "skills")))
    parser.add_argument("--no-pull", action="store_true", help="use the repo copy as it is, without contacting GitHub")
    parser.add_argument("--dry-run", action="store_true", help="show what would change without changing anything")
    parser.add_argument("--force", action="store_true", help="also replace CET skills you edited on this computer")
    parser.add_argument("--verbose", action="store_true", help="list every skill and where it was installed")
    parser.add_argument("--notify", action="store_true", help="show a desktop notification when something changed or failed")
    args = parser.parse_args()

    repo_dir, target_dir = Path(args.repo_dir).expanduser(), Path(args.target).expanduser()
    try:
        commit = "local copy" if args.no_pull else update_repo(repo_dir, args.repo_url)
        report = sync(repo_dir, target_dir, dry_run=args.dry_run, force=args.force)
    except (RuntimeError, OSError) as error:
        hint = f"Sync didn't work: {str(error).splitlines()[-1]}"
        offline = ("Could not resolve host", "unable to access", "Could not read from remote", "does not appear to be a git repository")
        if any(text in str(error) for text in offline):
            hint = "Sync didn't work: couldn't reach the CET skills repository. Check the internet connection, then try again."
        if "Authentication" in str(error) or "could not read Username" in str(error) or "not found" in str(error):
            hint = "Sync didn't work: this computer isn't signed in to GitHub. Run gh auth login, then try again."
        print(hint)
        if args.notify:
            notify("CET skills sync failed", hint)
        sys.exit(1)

    labels = [("added", "Added"), ("updated", "Updated"), ("removed", "Removed")]
    if not args.dry_run:
        record_news(repo_dir, report)
    print(summary_line(report, dry_run=args.dry_run))
    for item in report["skipped"]:
        print(f"  Needs a look: {item}")
    if not args.dry_run:
        bold, plain = ("\033[1m", "\033[0m") if sys.stdout.isatty() else ("", "")
        print("Your CET skills:")
        for title, summary in available_skills(target_dir):
            print(f"  {bold}{title}{plain}: {summary}".rstrip(": "))
    if args.verbose:
        for key, label in labels:
            for item in report[key]:
                print(f"  {label}: {item}")
        print(f"  Unchanged: {len(report['unchanged'])}  (from {commit}, into {target_dir})")
    if args.notify and not args.dry_run:
        parts = [f"{len(report[k])} {label.lower()}" for k, label in labels[:3] if report[k]]
        if report["skipped"]:
            parts.append(f"{len(report['skipped'])} need a look")
        if parts:
            names = [item.split()[0].rstrip(":") for k in ("added", "updated") for item in report[k]]
            detail = ("New or updated: " + ", ".join(names) + ". ") if names else ""
            notify("CET skills: " + ", ".join(parts), detail + "They apply from your next Claude conversation.")


if __name__ == "__main__":
    main()
