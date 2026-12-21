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

remove_schedule() {
  if [ "$OS" = "Darwin" ]; then
    launchctl bootout "gui/$(id -u)/$LABEL" >/dev/null 2>&1 || launchctl unload "$PLIST" >/dev/null 2>&1 || true
    rm -f "$PLIST"
  elif command -v crontab >/dev/null 2>&1; then
    (crontab -l 2>/dev/null | grep -v "$CRON_TAG") | crontab - 2>/dev/null || true
  fi
}

if [ "$SCHEDULE" = "off" ]; then
  remove_schedule
  say "Automatic CET skills sync is off. Your installed skills are unchanged."
  say "To sync by hand: python3 ~/.cet-skills/sync.py"
  exit 0
fi

# 1. What's needed
command -v git >/dev/null 2>&1 || fail "git isn't installed. On a Mac, run: xcode-select --install   then run this again."
PYTHON="$(command -v python3 || true)"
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

# 4. Automatic sync
remove_schedule
if [ "$OS" = "Darwin" ]; then
  mkdir -p "$HOME/Library/LaunchAgents"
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
    <string>$PYTHON</string>
    <string>$REPO_DIR/sync.py</string>
    <string>--notify</string>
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
   echo "$CRON_WHEN GIT_TERMINAL_PROMPT=0 \"$PYTHON\" \"$REPO_DIR/sync.py\" --notify >> \"$LOG\" 2>&1 $CRON_TAG") | crontab - \
    || fail "couldn't turn on the automatic sync. The skills are installed; sync by hand with: python3 ~/.cet-skills/sync.py"
else
  fail "this computer has no scheduler this script knows. The skills are installed; sync by hand with: python3 ~/.cet-skills/sync.py"
fi

if [ "$SCHEDULE" = "daily" ]; then WHEN_TEXT="every day"; else WHEN_TEXT="every Sunday"; fi
say "You're connected and syncing: CET skills are installed and update $WHEN_TEXT. Start a new Claude Code conversation to use them."
printf '%s\n' "$RESULT" | grep "Needs a look" || true
printf '%s\n' "$RESULT" | sed -n '/^Your CET skills:/,$p'
