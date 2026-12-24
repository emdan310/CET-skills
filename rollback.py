#!/usr/bin/env python3
"""Roll a skill back to an earlier published version, for the whole team.

    python3 ~/.cet-skills/rollback.py SKILL              # back to the version before the current one
    python3 ~/.cet-skills/rollback.py SKILL --to 1.0.0   # back to a chosen version
    python3 ~/.cet-skills/rollback.py SKILL --list       # show the published versions
    python3 ~/.cet-skills/rollback.py SKILL --dry-run    # show what would happen, change nothing

History is never rewritten. The earlier version's files are published again as
a new version (the next number up) through publish.py, so the same check runs,
and everyone gets the earlier behaviour back at their next sync. It also brings
back a skill that was removed from the repository. Needs write access, like
publishing.
"""
import argparse
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import publish  # noqa: E402
import sync  # noqa: E402


def metadata(text):
    lines, _ = publish.split_skill_md(text)
    return publish.read_metadata(lines)[1]


def history(repo_dir, name):
    """Published versions of a skill, newest first, as (commit, version, date, change)."""
    if sync.run_git(["rev-parse", "--is-shallow-repository"], cwd=repo_dir) == "true":
        sync.run_git(["fetch", "--quiet", "--unshallow", "origin"], cwd=repo_dir)
    log = sync.run_git(["log", "--format=%H %as", "HEAD", "--", f"skills/{name}"], cwd=repo_dir)
    versions, seen = [], set()
    for line in log.splitlines():
        commit, day = line.split()
        try:
            meta = metadata(sync.run_git(["show", f"{commit}:skills/{name}/SKILL.md"], cwd=repo_dir))
        except (RuntimeError, ValueError):
            continue  # the skill was removed in this commit, or its SKILL.md was unreadable
        version = meta.get("version", "")
        if version and version not in seen:
            seen.add(version)
            versions.append((commit, version, day, meta.get("change", "")))
    return versions


def export(repo_dir, commit, name, dest):
    """Write the skill's folder as it was at commit into dest; return the folder."""
    archive = subprocess.run(["git", "archive", commit, f"skills/{name}"], cwd=repo_dir, capture_output=True)
    if archive.returncode != 0:
        raise RuntimeError(archive.stderr.decode(errors="replace").strip() or "git archive failed")
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        safe = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
        tar.extractall(dest, **safe)
    return Path(dest) / "skills" / name


def main():
    parser = argparse.ArgumentParser(description="Roll a CET skill back to an earlier published version.")
    parser.add_argument("skill")
    parser.add_argument("--to", default="", help="the version to go back to (default: the one before the current)")
    parser.add_argument("--reason", default="", help="one sentence on why, added to the change note")
    parser.add_argument("--list", action="store_true", help="show the published versions and change nothing")
    parser.add_argument("--dry-run", action="store_true", help="show what would be published, change nothing")
    parser.add_argument("--repo-url", default=os.environ.get("CET_SKILLS_REPO", sync.DEFAULT_REPO_URL))
    parser.add_argument("--repo-dir", default=os.environ.get("CET_SKILLS_DIR", str(sync.HOME / ".cet-skills")))
    parser.add_argument("--target", default=os.environ.get("CET_SKILLS_TARGET", str(sync.HOME / ".claude" / "skills")))
    args = parser.parse_args()
    repo_dir = Path(args.repo_dir).expanduser()
    name = args.skill.strip().strip("/").split("/")[-1]

    with tempfile.TemporaryDirectory() as tmp:
        try:
            sync.update_repo(repo_dir, args.repo_url)
            versions = history(repo_dir, name)
            if not versions:
                raise RuntimeError(f"there is no published skill called {name!r}")
            current = sync.version_of(repo_dir / "skills" / name)

            if args.list:
                print(f"Published versions of {name}, newest first:")
                for _, version, day, change in versions:
                    mark = "  (current)" if version == current else ""
                    print(f"  {version}  {day}  {change}{mark}".rstrip())
                return

            if args.to:
                matches = [v for v in versions if v[1] == args.to]
                if not matches:
                    raise RuntimeError(f"{name} has no version {args.to}. Published: {', '.join(v[1] for v in versions)}")
                target = matches[0]
            else:
                earlier = [v for v in versions if v[1] != current]
                if not earlier:
                    raise RuntimeError(f"{name} has only ever had one version ({current}), so there's nothing to go back to")
                target = earlier[0]
            if target[1] == current:
                raise RuntimeError(f"{name} is already at {current}")

            folder = export(repo_dir, target[0], name, tmp)
            change = f"Rolled back to {target[1]}." + (f" {args.reason.strip()}" if args.reason.strip() else "")
            command = [sys.executable, str(HERE / "publish.py"), str(folder), "--change", change,
                       "--repo-url", args.repo_url, "--repo-dir", str(repo_dir), "--target", args.target]
            if args.dry_run:
                command.append("--dry-run")
            result = subprocess.run(command, capture_output=True, text=True)
        except (RuntimeError, ValueError, OSError, tarfile.TarError) as error:
            print(f"Not rolled back: {str(error).splitlines()[-1]}")
            sys.exit(1)

    output = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or not output.startswith(("Published", "Ready")):
        for old in ("Not published:", "Nothing to publish:"):
            output = output.replace(old, "Not rolled back:", 1)
        print(output)
        sys.exit(result.returncode or 1)
    new_version = re.search(r"\b\d+\.\d+\.\d+\b", output).group(0)
    if not current:
        print(f"{'Ready to restore' if args.dry_run else 'Restored'} {name} {target[1]}, which had been removed."
              + ("" if args.dry_run else " The team gets it at their next sync."))
    elif args.dry_run:
        print(f"Ready to roll back {name} from {current} to {target[1]}, published as {new_version}.")
    else:
        print(f"Rolled back {name} from {current} to {target[1]} (published as {new_version}). The team gets it at their next sync.")


if __name__ == "__main__":
    main()
