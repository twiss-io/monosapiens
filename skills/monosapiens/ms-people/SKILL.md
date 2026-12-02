---
name: ms-people
description: "Use for Mono Sapiens people: Rolodex cards, last met, nudges, birthdays."
version: 1.0.0
metadata:
  hermes:
    tags: [monosapiens, people, crm, rolodex]
    related_skills: [ms-vault, ms-frameworks, ms-capture, ms-rhythms, google-workspace]
---

# Mono Sapiens · 05 People & Relationships

A personal Rolodex, not a sales CRM. Load `ms-vault` first; FORM-HD and circles are in `ms-frameworks`.

## Files

- `05-people/people/<slug>.md`: one card per person, from `_template.md`. Frontmatter: `name, relationship, circle, birthday, last_met, next_touch, annual_budget, spent_this_year, email, tags`. Body: FORM-HD, then "Notes from meetings" (newest first).
- `05-people/circles.md`: who is in each circle and why.
- `11-lifestyle/favourite-places.md`: places with average spend and who the person goes with.

## Creating and updating cards

- New name in conversation → check for an existing card (match name, nickname, email). If none, create one with what you know and `circle: monthly` unless told otherwise. Ask the circle later, in one batch.
- After any meeting the person mentions: set `last_met`, add a dated note (what you talked about, their news, follow-ups), fill any FORM-HD facts learned. Keep the person's words for opinions.
- Ask before storing anything sensitive about a third party (health, money troubles). Store it as `sensitivity: private` if yes.
- Never store other people's IC numbers, addresses beyond city, or account details.

## Sync from Google (if connected)

Weekly (inside the weekly review) or on request:
1. Calendar: past 7 days of events. For attendees matching a card (by email or name), set `last_met` to the event date if newer.
2. Gmail: `gmail search "newer_than:7d"` (sent and received). Matching a card's `email` counts as contact, not a meeting: note it as `last_contact` and do not change `last_met`.
3. Unknown attendees who appear twice or more → suggest a new card.
Report the changes in a short list. Read-only; never send.

## Due list and nudges

`next_touch` = `last_met` + circle interval (weekly 7d, monthly 31d, quarterly 92d, yearly 365d) unless set by hand. Archive is never due.
- Morning brief: up to 3 people due today/overdue, plus birthdays in 7 days.
- Monthly check (ms-rhythms): all overdue people and next month's birthdays. For each, one proposed action: a draft message in the person's voice referencing the last note, a suggested date from free calendar time, and a place from `favourite-places.md` they have been to together or that fits.
- Budget: if `spent_this_year` is far above or below `annual_budget`, mention it.

## Events and gatherings

When the person wants to host something: propose a guest list from circles and tags, a date that avoids clashes, a venue within budget, and draft invites. Nothing is sent or booked without a yes for each step.

## Before a meeting

Give a 3-line prep: who they are to the person, last time and what was said, open follow-ups and one thing to ask about (from Dreams/Family).
