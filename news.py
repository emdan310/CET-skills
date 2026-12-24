#!/usr/bin/env python3
"""Tell Claude Code about new and updated CET skills, in whatever chat the person is in.

install.sh registers this as a Claude Code hook in ~/.claude/settings.json, for
two moments: when a conversation starts, and each time the person sends a
message. So an ongoing chat gets the news too, at the next message after a sync.
When the last sync added or updated skills that haven't been announced yet, it
shows a one-line notice and asks Claude to open its reply with what's new and the
full list of skills. Each update is announced once, in one chat. It never blocks
anything: any problem just means no notice.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def describe(weekday, hour, minute):
    """'every Sunday at 10:00' or 'every day at 10:00' (weekday None means every day)."""
    day = "every day" if weekday is None else "every " + DAYS[int(weekday) % 7]
    return f"{day} at {int(hour):02d}:{int(minute):02d}"


def schedule_line(home):
    """When the automatic sync runs on this computer, as a sentence, or "" if it can't be read.

    Reads what install.sh set up: the LaunchAgent on a Mac, the tagged crontab line on Linux.
    """
    try:
        plist = home / "Library" / "LaunchAgents" / "com.cetsandbox.skills-sync.plist"
        if plist.exists():
            import plistlib

            when = plistlib.loads(plist.read_bytes()).get("StartCalendarInterval", {})
            text = describe(when.get("Weekday"), when.get("Hour", 10), when.get("Minute", 0))
        else:
            import subprocess

            crontab = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=3).stdout
            line = next(l for l in crontab.splitlines() if "# cet-skills-sync" in l)
            minute, hour, _, _, weekday = line.split()[:5]
            text = describe(None if weekday == "*" else weekday, hour, minute)
        return f"Your skills update automatically {text}."
    except Exception:
        return ""


def main():
    try:
        try:
            event = json.loads(sys.stdin.read() or "{}").get("hook_event_name") or "SessionStart"
        except ValueError:
            event = "SessionStart"
        if event not in ("SessionStart", "UserPromptSubmit"):
            return
        import sync

        news_path = HERE / sync.NEWS_NAME
        news = json.loads(news_path.read_text(encoding="utf-8"))
        target = sync.HOME / ".claude" / "skills"
        title = lambda name: sync.skill_summary(target / name)[0]
        added = [title(n) for n in news.get("added", [])]
        updated = [title(n) for n in news.get("updated", [])]
        if not added and not updated:
            return
        parts = []
        if added:
            parts.append("added " + ", ".join(added))
        if updated:
            parts.append("updated " + ", ".join(updated))
        headline = "CET skills synced: " + "; ".join(parts) + "."
        skills = sync.available_skills(target)
        listing = "\n".join(f"- **{title}**: {summary}".rstrip(": ") for title, summary in skills)
        signposted = "**CET skills synced:** " + "; ".join(parts) + "."
        opening = " ".join(filter(None, [signposted, schedule_line(sync.HOME)]))
        context = (
            "The CET skills on this computer were just updated by the background sync. "
            "Open your reply with exactly these lines, then a blank line, then answer the person as normal:\n\n"
            f"{opening}\n\n### Your available CET skills\n\n{listing}"
        )
        print(json.dumps({
            "systemMessage": headline,
            "hookSpecificOutput": {"hookEventName": event, "additionalContext": context},
        }))
        news_path.unlink()
    except Exception:
        return


if __name__ == "__main__":
    main()
