# Weekly scheduled task (Windows only)

On a Mac or Linux, `install.sh` schedules the sync itself, so this isn't needed. On Windows, each person adds this once, as a scheduled task in Claude on their own computer, set to run every Sunday. It must run on the computer itself, not in the cloud, because it installs the skills into that computer's Claude.

Copy everything in the box as the task's prompt:

```
Update my CET skills.

1. If the folder ~/.cet-skills does not exist yet, run:
   git clone https://github.com/emdan310/CET-skills.git ~/.cet-skills
2. Bring the copy up to date, so a fixed script arrives even if the old one is broken:
   git -C ~/.cet-skills fetch --depth 1 origin HEAD
   git -C ~/.cet-skills reset --hard FETCH_HEAD
3. Run:
   python ~/.cet-skills/sync.py --no-pull
   If step 2 failed, run python ~/.cet-skills/sync.py instead.
4. Reply with only the first line the script printed.

If the script fails because this computer can't sign in to GitHub, tell me that and stop. Do not change any skill files yourself, and do not run the script with --force unless I ask.
