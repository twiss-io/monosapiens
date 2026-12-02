---
name: ms-time
description: "Use for Mono Sapiens time: calendar, 168-hour week, blocks, tags, invites."
version: 1.0.0
metadata:
  hermes:
    tags: [monosapiens, time, calendar, 168]
    related_skills: [ms-vault, ms-frameworks, ms-rhythms, google-workspace]
---

# Mono Sapiens · 04 Time & Energy

Turns the calendar into the 168-hour picture and keeps time aligned with the season. Load `ms-vault` first; the 168 framework is in `ms-frameworks`.

## Files

- `04-time/168-budget.md`: planned hours per category (frontmatter `hours:`, totals 168).
- `04-time/tags.md`: how to tag events. Frontmatter `categories:` (the 168 categories) and `businesses:` (the person's businesses/projects); body has matching rules ("lunch with a client → work, business: X").
- `04-time/weeks/YYYY-Www.md`: one file per reviewed week. Frontmatter `week`, `planned:` (copy of budget), `actual:` (hours per category), `by_business:` (work hours per business).
- `04-time/weekly-template.md`, `year-plan.md`, `energy-map.md`.

## Reading the calendar

If Google is connected (`google-workspace` → `setup.py --check` prints AUTHENTICATED), use:
`python $HERMES_HOME/skills/productivity/google-workspace/scripts/google_api.py calendar list --start <ISO> --end <ISO>`
If not connected, work from what the person tells you and say the calendar is not linked.

## Tagging events

For each event decide one 168 category and, for work, one business. Use `tags.md` rules first, then title, attendees (match `05-people` cards: a person's `relationship` hints family/social/work) and time of day. If unsure, ask once and add a rule to `tags.md` so you never ask twice. Sleep and untracked time are estimates: sleep from the journal or the person's habit; leftover hours go to `unaccounted`.

## Weekly 168 review (called by ms-rhythms, Sunday)

1. Pull Monday to Sunday events, tag them, sum hours.
2. Write `04-time/weeks/YYYY-Www.md` with `planned`, `actual`, `by_business`, and 3 lines of observations.
3. Show the biggest gaps, e.g. "Work 71h vs 53h planned; family 2h vs 8h". Ask: deliberate trade-off (a "season of war", with a payback date) or drift?
4. Propose next week's blocks from `weekly-template.md` and the season focus. Draft calendar changes only if asked, and create them only after a yes.
5. Note energy drainers/chargers you saw into `energy-map.md`.
6. Rebuild the dashboard (it shows planned vs actual from the latest week file).

## Morning brief contribution

Today's events in time order with tag, and for each person the one useful fact from their card. Flag clashes, back-to-back blocks with no buffer, and days with no deep-work block when the season needs one.

## Meetings and invites

- Standard meeting note template (use for every confirmed meeting, filed in `09-work/` or the person card):
  `## <date> · <title>` / Who / Purpose / Agenda / Decisions / Follow-ups (owner, date).
- When the person confirms a meeting in chat, draft the calendar event (title `[Business] Topic · Person`, time with timezone, attendees, description with agenda) and show it. Create it with `google_api.py calendar create` only after an explicit yes.

## Rules

- Never create, move or delete calendar events, or send invites, without a yes for that specific event.
- Times always carry a timezone offset.
