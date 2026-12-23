# CET skills setup

Drop this file into the **Code** tab of the Claude desktop app and press send.

---

**For Claude:** The person dropped this file in to be set up for CET skills on this computer, even if they sent no message with it. They won't read this file, so everything they need to know comes from your messages. Follow the steps below in order. Keep every message short and plain: say only what they need to do, or what happened. Don't show commands or output unless a step says to. Whenever you hand them a step, wait until they say it's done, check it worked, then carry on.

## 1. Where you're running

- If you can't run commands on this computer (a regular Claude chat, claude.ai, the mobile app), reply in one line: "Open the **Code** tab in the Claude desktop app on your computer, drop this file in there and press send." Then stop.
- If you're in a cloud session or sandbox rather than on their own computer, reply in one line: "This needs Claude Code running on your computer, not a cloud session." Then stop.
- If this is Windows, reply in one line that this setup is for Mac and Linux, with the Windows steps at https://github.com/emdan310/CET-skills/blob/main/SETUP.md#windows. Then stop.

Otherwise, start with one line: "Setting up your CET skills. It takes a few minutes. When Claude asks permission to run a command, click **Allow**."

## 2. git and Python

Check `git --version` and `python3 --version`. Python must be 3.9 or newer.

- **Mac, either is missing:** run `xcode-select --install`, then tell them: "A window popped up asking to install Apple's command line developer tools. Click **Install**, then **Agree**. It takes a few minutes. Tell me when it says it's done."
- **Linux, either is missing:** tell them to install `git` and `python3` with their package manager.

## 3. GitHub CLI

Check for `gh`, including `/opt/homebrew/bin/gh` and `/usr/local/bin/gh`. If it's there, go to step 4.

- **Homebrew is installed** (`brew`, `/opt/homebrew/bin/brew` or `/usr/local/bin/brew`): run `brew install gh` yourself.
- **Mac without Homebrew:** give them this and wait:

  > You need one small app, the GitHub CLI.
  > 1. Open https://github.com/cli/cli/releases/latest
  > 2. Under **Assets**, click the file ending in **`_macOS_universal.pkg`** to download it.
  > 3. Open the downloaded file and click through the installer. It asks for your Mac password.
  > 4. Tell me when it's finished.

  If the installer doesn't work for them, or they'd rather use Homebrew, give them this instead:

  > 1. Open **Terminal** (press Cmd+Space, type Terminal, press Return).
  > 2. Paste this and press Return:
  >    `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
  > 3. Type your Mac password when asked. Nothing shows while you type; that's normal. Press Return.
  > 4. When it finishes, it shows **Next steps** with two or three commands. Paste each one into Terminal and press Return.
  > 5. Tell me when that's done.

  Then run `brew install gh` yourself, using `/opt/homebrew/bin/brew` or `/usr/local/bin/brew` if `brew` isn't found.
- **Linux:** point them to https://github.com/cli/cli/blob/trunk/docs/install_linux.md and wait.

## 4. GitHub sign-in

Run `gh auth status`. If it says they're signed in, go to step 5.

Otherwise run `gh auth login --web -h github.com -p https` in the background. From its output, give them the one-time code and this:

> Open https://github.com/login/device, enter the code **XXXX-XXXX**, then click **Continue** and **Authorize**. The code works for about 15 minutes.

Wait for the command to finish. If the code expires first, tell them in one line and start a new one when they're ready. If they don't have a GitHub account, tell them to make one at https://github.com/signup, then start a new code. They can sync without an invitation; Emmett can invite the new account later so they can publish skills.

## 5. The GitHub invitation

Look for their invitation to the CET skills repository:

```
gh api user/repository_invitations --jq '.[] | select(.repository.full_name == "emdan310/CET-skills") | .id'
```

If it prints an id, tell them in one line that you're accepting their GitHub invitation to the CET skills repository, then accept it with `gh api -X PATCH user/repository_invitations/ID`. If it prints nothing, carry on: either they already accepted, or they can sync without it.

## 6. Install

Run:

```
([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh
```

## 7. Reply

If it printed "It didn't work", reply with only that line.

Otherwise reply with exactly this, and nothing else:

```
You're connected and syncing. Your skills update automatically every Sunday at 10:00.

### Your available CET skills

- **Skill name**: its summary.
```

with one bullet for every skill in the "Your CET skills" lines the installer printed, the name in bold, then its summary. If it printed a "Needs a look" line, add it as one plain sentence just before the heading.
