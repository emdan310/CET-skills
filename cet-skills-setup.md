# CET skills setup

On your computer, open the Claude desktop app, go to the **Code** tab, drop this file in, type **set me up** and press send.

---

**For Claude:** The person sent this file, usually with "set me up", to get CET skills set up on this computer. They won't read this file. Do every step you can yourself. When they must do something, send only the short message given here, wait for them to say it's done, check it worked, then carry on. Don't show commands or output. If a step still fails after that, stop and use the failure reply in step 7.

## 1. Check where you are

- **Can't run commands here** (a regular chat, claude.ai, the phone app): say "This only works on a computer. Open the Claude desktop app, go to the **Code** tab, drop this file in and type **set me up**." Stop.
- **Cloud session or sandbox:** say "This needs the Claude desktop app on your own computer, not a cloud session." Stop.
- **Windows:** say "This setup is for Mac. For Windows, follow https://github.com/emdan310/CET-skills/blob/main/SETUP.md#windows" Stop.

Otherwise say: "Setting up your CET skills. Click **Allow** whenever I ask to run something."

## 2. git and Python

Check `git --version` and `python3 --version` (3.9 or newer).

- **Missing on a Mac:** run `xcode-select --install`, then say:
  > A window popped up. Click **Install**, then **Agree**. Tell me when it's done.
- **Missing on Linux:** say "Please install git and python3, then tell me."

## 3. GitHub CLI

Look for `gh`, also at `/opt/homebrew/bin/gh` and `/usr/local/bin/gh`. If found, skip to step 4.

- **Homebrew is installed** (`brew`, `/opt/homebrew/bin/brew` or `/usr/local/bin/brew`): run `brew install gh`.
- **Mac without Homebrew:** download GitHub's installer and open it:
  ```
  url=$(curl -fsSL https://api.github.com/repos/cli/cli/releases/latest | grep -o 'https://[^"]*macOS_universal\.pkg' | head -1) && curl -fsSL -o ~/Downloads/gh.pkg "$url" && open ~/Downloads/gh.pkg
  ```
  Then say:
  > An installer opened. Click **Continue** until **Install**, enter your Mac password, then click **Close**. Tell me when it's done.

  Then delete `~/Downloads/gh.pkg`. If the installer fails, say:
  > Open **Terminal** (press Cmd+Space, type Terminal, press Return). Paste this line, press Return, and type your Mac password when asked (it stays hidden):
  > `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
  > When it finishes, paste and run the lines under **Next steps**. Tell me when it's done.

  Then run `brew install gh` (use `/opt/homebrew/bin/brew` if `brew` isn't found).
- **Linux:** say "Please install the GitHub CLI from https://github.com/cli/cli/blob/trunk/docs/install_linux.md, then tell me."

## 4. GitHub sign-in

If `gh auth status` says they're signed in, skip to step 5.

Run `gh auth login --web -h github.com -p https` in the background. It prints a one-time code and copies it. Open the page with `open https://github.com/login/device` (`xdg-open` on Linux), then say:
> GitHub opened in your browser. Paste the code **XXXX-XXXX**, then click **Continue** and **Authorize**.

Wait for the command to finish. The code lasts about 15 minutes. If it expires, start a new one and send the same message. If they have no GitHub account, say "Make a free account at https://github.com/signup, then tell me." and start a new code.

## 5. GitHub invitation

Run:
```
gh api user/repository_invitations --jq '.[] | select(.repository.full_name == "emdan310/CET-skills") | .id'
```
If it prints an id, accept it with `gh api -X PATCH user/repository_invitations/ID`. If it prints nothing, carry on.

## 6. Install

```
([ -d ~/.cet-skills ] || gh repo clone emdan310/CET-skills ~/.cet-skills) && ~/.cet-skills/install.sh
```

## 7. Reply

If it printed "It didn't work", don't try other ways to install. Reply with only this, the first line in plain words:

```
Setup didn't finish: <what went wrong, in plain words>.
Send this message to Emmett.

Details: <the "It didn't work" line, exactly as printed>
```

For example:
- Can't reach the repository: "Setup didn't finish: GitHub wouldn't let this computer get the CET skills."
- Couldn't turn on the automatic sync: "Setup didn't finish: your skills are installed, but weekly updates couldn't be turned on."

Otherwise reply with exactly this and nothing else, with one bullet for every skill in its "Your CET skills" lines:

```
You're connected and syncing. Your skills update automatically every Sunday at 10:00.

### Your available CET skills

- **Skill name**: its summary.
```

If it printed "Needs a look", add that as one plain sentence just before the heading.
