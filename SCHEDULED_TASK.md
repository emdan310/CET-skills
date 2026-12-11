# Weekly scheduled task

Each person adds this once, as a scheduled task in Claude on their own computer, set to run every Sunday. It must run on the computer itself, not in the cloud, because it installs the skills into that computer's Claude.

Copy everything in the box as the task's prompt:

```
Update my CET skills.

1. If the folder ~/.cet-skills does not exist yet, run:
   git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills
2. Run:
   python3 ~/.cet-skills/sync.py
   (On Windows, use python instead of python3.)
3. Reply in a few lines with what the script printed: which skills were added, updated or removed, and anything listed under "Needs a look". If nothing changed, say so in one line.

If the script fails because this computer can't sign in to GitHub, tell me that and stop. Do not change any skill files yourself, and do not run the script with --force unless I ask.
