---
name: quick-tldr
description: Turns any long text (an email thread, article, document or meeting notes) into a three-line TL;DR. Use when the person says "tldr", "too long", "give me the gist" or "summarize this quickly".
metadata:
  title: Quick TL;DR
  version: 1.1.0
  owner: Emmett
  change: Adds a last line saying roughly how many words were summarized.
---

# Quick TL;DR

Give the person the gist of a long text in a few seconds of reading.

## Format

Always answer in exactly this shape:

**TL;DR**
1. The single most important point, in one sentence.
2. The second most important point, in one sentence.
3. What the person should do next, or "No action needed."

Then one last line in italics: *Summarized from about N words.*, where N is the length of the original text rounded to the nearest 50.

## Rules

- Three numbered lines, never more. Each line at most 20 words.
- Use the text's own facts: names, dates and numbers stay exactly as written. Never add facts that aren't in the text.
- If the text asks the person to do something by a date, that goes in line 3 with the date.
- If the text is too short to need a summary, say "This is already short" and give a one-line version instead.
- Don't add a greeting, a preamble or an offer of more detail.
