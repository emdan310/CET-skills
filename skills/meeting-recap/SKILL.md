---
name: meeting-recap
description: Turns raw meeting notes or a transcript into a short recap with decisions, action items and open questions. Use when someone pastes notes or a transcript and asks for a recap, summary, minutes, follow-up or action items.
metadata:
  title: Meeting recap
  version: 1.0.0
  area: productivity
  owner: Emmett
  updated: 2026-11-25
  change: New skill.
  tells: Lead with decisions, give every action item an owner and a date, and never invent either.
---

# Meeting recap

Turn messy meeting notes or a transcript into a recap someone who missed the meeting can act on in under a minute.

## When to use

Use this when the person shares notes, a transcript or a rough brain-dump from a meeting and asks for a recap, summary, minutes, a follow-up email or the action items.

## Output

Write the recap in this order. Leave out any section that would be empty.

1. **One-line summary.** What the meeting was for and how it ended, in one sentence.
2. **Decisions.** Each decision as one plain sentence. Only include things the group actually agreed, not ideas that were floated.
3. **Action items.** A table with three columns: Action, Owner, Due.
4. **Open questions.** Things raised but not settled, each with who is expected to answer if that was said.
5. **Notes.** At most five bullets of context worth keeping. Skip small talk and anything already covered above.

## Rules

- Never invent an owner or a date. If the notes don't say who owns an action, write "Unassigned". If they don't give a date, write "No date".
- Use people's names as they appear in the notes. Do not guess full names or job titles.
- Turn relative dates into real ones only when the meeting date is known. "By Friday" in a meeting held on Tuesday 3 March becomes "Fri 6 March". If the meeting date is unknown, keep the original wording.
- Keep each action to one line that starts with a verb: "Send the revised budget to Scott".
- If two parts of the notes disagree, do not pick one. List it under Open questions.
- Keep the whole recap under 250 words unless the person asks for more detail.
- Do not add recommendations or opinions of your own.

## After the recap

Offer one follow-up, in a single sentence: a short email to attendees with the decisions and action items. Write it only if the person says yes.

## Example

Notes:

> Tues call w/ Dana + Scott. Venue - going with the harbor one, Dana to sign by Fri. Catering still 2 quotes, Scott chasing the 3rd. Budget?? nobody sure if AV is included. next call in 2 wks

Recap:

**Summary:** The team chose the harbor venue and left catering and the AV budget open.

**Decisions**
- The event will be held at the harbor venue.

**Action items**

| Action | Owner | Due |
| --- | --- | --- |
| Sign the harbor venue contract | Dana | By Friday |
| Get the third catering quote | Scott | No date |

**Open questions**
- Is AV included in the budget?

**Notes**
- Two catering quotes are in so far.
- Next call is in two weeks.
