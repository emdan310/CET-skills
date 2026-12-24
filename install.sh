#!/bin/bash
# Set up CET skills on this computer, in one go.
#
#   (gh auth status >/dev/null 2>&1 || gh auth login --web -h github.com -p https) && ([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh
#
# It checks what's needed, installs the skills into ~/.claude/skills, and sets
# this computer to sync them automatically every Sunday at 10:00 (or the next
# time the computer is awake). A notification appears when something changes.
#
#   ~/.cet-skills/install.sh --daily       sync every day at 10:00 instead
#   ~/.cet-skills/install.sh --uninstall   stop the automatic sync (skills stay)
#
# macOS and Linux. On Windows, follow SETUP.md instead.
set -u

REPO_URL="${CET_SKILLS_REPO:-https://github.com/emdan310/CET-skills.git}"
REPO_DIR="$HOME/.cet-skills"
LABEL="com.cetsandbox.skills-sync"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$REPO_DIR/sync.log"
CRON_TAG="# cet-skills-sync"
SCHEDULE="weekly"

say() { printf '%s\n' "$*"; }
fail() { printf "It didn't work: %s\n" "$*"; exit 1; }

for arg in "$@"; do
  case "$arg" in
    --daily) SCHEDULE="daily" ;;
    --uninstall) SCHEDULE="off" ;;
    *) fail "unknown option $arg (use --daily or --uninstall)" ;;
  esac
done

OS="$(uname -s)"
PYTHON="$(command -v python3 || true)"

remove_schedule() {
  if [ "$OS" = "Darwin" ]; then
    launchctl bootout "gui/$(id -u)/$LABEL" >/dev/null 2>&1 || launchctl unload "$PLIST" >/dev/null 2>&1 || true
    rm -f "$PLIST"
  elif command -v crontab >/dev/null 2>&1; then
    (crontab -l 2>/dev/null | grep -v "$CRON_TAG") | crontab - 2>/dev/null || true
  fi
}

# Claude Code hooks that announce new and updated skills in whatever chat is open (see news.py).
set_hook() {
  "$PYTHON" - "$1" "$PYTHON" "$REPO_DIR/news.py" <<'PY'
import json, sys
from pathlib import Path
action, python, script = sys.argv[1], sys.argv[2], sys.argv[3]
path = Path.home() / ".claude" / "settings.json"
try:
    settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
except ValueError:
    sys.exit(0)  # leave a settings file we can't read alone
if not isinstance(settings, dict):
    sys.exit(0)
hooks = settings.setdefault("hooks", {})
for event in ("SessionStart", "UserPromptSubmit"):
    groups = [g for g in hooks.get(event, []) if not any("cet-skills/news.py" in h.get("command", "") for h in g.get("hooks", []))]
    if action == "add":
        groups.append({"hooks": [{"type": "command", "command": f'"{python}" "{script}"', "timeout": 10}]})
    if groups:
        hooks[event] = groups
    else:
        hooks.pop(event, None)
if not hooks:
    settings.pop("hooks", None)
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
PY
}

if [ "$SCHEDULE" = "off" ]; then
  remove_schedule
  set_hook remove 2>/dev/null || true
  say "Automatic CET skills sync is off. Your installed skills are unchanged."
  say "To sync by hand: python3 ~/.cet-skills/sync.py"
  exit 0
fi

# 1. What's needed
command -v git >/dev/null 2>&1 || fail "git isn't installed. On a Mac, run: xcode-select --install   then run this again."
[ -n "$PYTHON" ] || fail "Python 3 isn't installed. On a Mac, run: xcode-select --install   then run this again."
"$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null \
  || fail "Python 3.9 or newer is needed. You have $("$PYTHON" --version 2>&1)."
# Let git use the GitHub CLI sign-in, so the automatic sync can reach the private repository.
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  gh auth setup-git >/dev/null 2>&1 || true
fi
if ! GIT_TERMINAL_PROMPT=0 git ls-remote "$REPO_URL" HEAD >/dev/null 2>&1; then
  fail "this computer can't reach the CET skills repository. Accept the GitHub invitation (https://github.com/notifications), then run this again. If it still fails, sign in with: gh auth login --web"
fi

# 2. The repository copy
if [ ! -d "$REPO_DIR/.git" ]; then
  git clone --depth 1 "$REPO_URL" "$REPO_DIR" >/dev/null 2>&1 || fail "couldn't download the repository into $REPO_DIR."
fi

# 3. First sync
PREFIX="Sync didn't work: "
RESULT="$("$PYTHON" "$REPO_DIR/sync.py" --repo-url "$REPO_URL" 2>&1)" || fail "${RESULT#"$PREFIX"}"
rm -f "$REPO_DIR/news.json"  # this setup's own reply already lists the skills

# 4. Automatic sync
remove_schedule
# The scheduled job brings the repository copy up to date with git first, then runs
# sync.py on it. So if a broken sync.py is ever pushed, a fix pushed after it still
# arrives at the next run. If git can't fetch, sync.py runs as usual and reports why.
JOB="if git -C \"$REPO_DIR\" fetch -q --depth 1 origin HEAD && git -C \"$REPO_DIR\" reset -q --hard FETCH_HEAD; then exec \"$PYTHON\" \"$REPO_DIR/sync.py\" --no-pull --notify; else exec \"$PYTHON\" \"$REPO_DIR/sync.py\" --notify; fi"
if [ "$OS" = "Darwin" ]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  JOB_XML="$(printf '%s' "$JOB" | sed 's/&/\&amp;/g')"
  if [ "$SCHEDULE" = "daily" ]; then
    WHEN="<dict><key>Hour</key><integer>10</integer><key>Minute</key><integer>0</integer></dict>"
  else
    WHEN="<dict><key>Weekday</key><integer>0</integer><key>Hour</key><integer>10</integer><key>Minute</key><integer>0</integer></dict>"
  fi
  cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/sh</string>
    <string>-c</string>
    <string>$JOB_XML</string>
  </array>
  <key>StartCalendarInterval</key>$WHEN
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
    <key>GIT_TERMINAL_PROMPT</key><string>0</string>
  </dict>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict>
</plist>
PLIST
  launchctl bootstrap "gui/$(id -u)" "$PLIST" >/dev/null 2>&1 || launchctl load "$PLIST" >/dev/null 2>&1 \
    || fail "couldn't turn on the automatic sync. The skills are installed; sync by hand with: python3 ~/.cet-skills/sync.py"
elif command -v crontab >/dev/null 2>&1; then
  if [ "$SCHEDULE" = "daily" ]; then CRON_WHEN="0 10 * * *"; else CRON_WHEN="0 10 * * 0"; fi
  (crontab -l 2>/dev/null | grep -v "$CRON_TAG"; \
   echo "$CRON_WHEN export GIT_TERMINAL_PROMPT=0; { $JOB; } >> \"$LOG\" 2>&1 $CRON_TAG") | crontab - \
    || fail "couldn't turn on the automatic sync. The skills are installed; sync by hand with: python3 ~/.cet-skills/sync.py"
else
  fail "this computer has no scheduler this script knows. The skills are installed; sync by hand with: python3 ~/.cet-skills/sync.py"
fi

set_hook add 2>/dev/null || true
if [ "$SCHEDULE" = "daily" ]; then WHEN_TEXT="every day"; else WHEN_TEXT="every Sunday"; fi
say "You're connected and syncing: CET skills are installed and update $WHEN_TEXT. Start a new Claude Code conversation to use them."
printf '%s\n' "$RESULT" | grep "Needs a look" || true
printf '%s\n' "$RESULT" | sed -n '/^Your CET skills:/,$p'
