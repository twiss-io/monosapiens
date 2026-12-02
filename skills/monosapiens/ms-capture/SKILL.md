---
name: ms-capture
description: "Use when the person shares anything to remember. Files it to pillars."
version: 1.0.0
metadata:
  hermes:
    tags: [monosapiens, capture, filing]
    related_skills: [ms-vault, ms-frameworks]
---

# Mono Sapiens capture

Turns anything the person says, forwards or records into vault updates. Load `ms-vault` first.

## Inputs

Chat messages, voice-note transcripts, meeting transcripts (e.g. from Noted or Fathom), screenshots described in chat, articles or posts they share, calendar events, emails they forward.

## Procedure

1. **Read it and pull out the facts.** People, dates, decisions, numbers, feelings, follow-ups, ideas, lessons.
2. **Tag pillars.** Most inputs touch 2 to 4 pillars. Example: "Dinner with Chris, he's expanding to Bangkok, wants me as advisor, I was tired after" → 05-people (Chris), 09-work (opportunity), 04-time (energy).
3. **File each fact where it belongs:**
   - Person mentioned → create or update `05-people/people/<slug>.md` from `_template.md`. Set `last_met` if they met. Add a dated note under "Notes from meetings". Fill FORM fields you learned.
   - Opportunity → create a deal card in `09-work/deals/` (see `ms-frameworks` → deal card). Ask for missing Budget / Authority / Need / Timeline later, not all at once.
   - Decision made → append to `09-work/decision-log.md` with options, reasoning and choice.
   - Health data (test result, weight, sleep, meal) → `03-health/tests/` or `03-health/logs/`.
   - Idea worth posting → `08-brand/content-ideas.md`.
   - Lesson or skill → `06-learning/skills-inventory.md` or `learning-queue.md`.
   - Story worth retelling → new file in `02-identity/story-bank/`.
   - Feeling, reflection, energy → today's journal `journal/YYYY/YYYY-MM-DD.md`.
   - Anything unclear → `inbox/` with a one-line question for later.
4. **Link.** Each new or updated note links to the others it relates to.
5. **Follow-ups.** List action items back to the person as drafts ("Draft reply to Chris?", "Block 2h Thursday for the proposal?"). Do nothing external without a yes.
6. **Confirm in one or two lines** what you filed and where. Do not paste the whole note back.
7. **Rebuild the dashboard.**

## Rules

- Keep the person's own words for feelings and opinions; summarise facts.
- If a new fact contradicts the vault (e.g. a goal changed), do not overwrite. Ask: "Your north star says X, you just said Y. Update it?"
- Never file passwords, account numbers or IC numbers. If shared, tell the person you left them out.
