---
name: ms-rhythms
description: "Use for Mono Sapiens briefs, journals and life reviews. Daily to yearly."
version: 1.1.0
metadata:
  hermes:
    tags: [monosapiens, review, brief, journal, cron]
    related_skills: [ms-vault, ms-frameworks, ms-time, ms-people, ms-onboarding, google-workspace]
---

# Mono Sapiens rhythms

The recurring check-ins that keep the clone alive. Each can run on request ("give me my morning brief") or as a scheduled job. Only create a scheduled job when the person asks for it; confirm the time first.

Load `ms-vault` first. Always rebuild the dashboard after a rhythm writes to the vault.

## Morning brief (daily, ~07:30)

Read: `00-core/current-season.md`, today's calendar if connected (see `ms-time`), `05-people` cards due (see `ms-people`), open deals with `decide_by` within 7 days, `03-health/goals-and-plan.md`, yesterday's journal.
If `setup.status` in `00-core/profile.md` is not `done`, open with one line offering to finish setup (`ms-setup`).
Output, max ~10 lines:
1. One line: what matters most today, tied to the season focus.
2. Today's blocks and who you are meeting, with one useful fact per person from their card ("last met 4 months ago; was planning Bangkok").
3. People to reach, birthdays this week.
4. Decisions due.
5. One health nudge.

## Evening journal (daily, ~21:00)

**First, the capture sweep** (safety net for anything not filed during the day):
1. Search today's sessions in this profile (session search / chat history) for the person's messages since the last sweep (`last_sweep` in `00-core/profile.md` frontmatter; default: start of today).
2. For each message with something worth keeping (people, decisions, deals, feelings, ideas, health data), check the vault was updated. If not, run `ms-capture` on it.
3. Set `last_sweep` to now. Tell the person in one line what you filed ("Swept 14 messages, filed 2 things you'd mentioned: Chris's Bangkok idea, the gout flare-up").

Then ask three questions, one at a time:
1. What happened today that mattered?
2. Energy 1 to 10, and what drained or charged you?
3. Anything to remember, decide or follow up?
Write `journal/YYYY/YYYY-MM-DD.md` with frontmatter `type: journal`, `energy`, `pillars: [..]`, then run `ms-capture` on the content.

**Then, onboarding drip** (only if `onboarding_mode: drip` and onboarding is not done): load `ms-onboarding` and ask 2 questions as described in its "Drip" section. "Not tonight" skips it.

## Weekly 168 review (Sunday)

Follow `ms-time` → "Weekly 168 review" (it tags the calendar and writes `04-time/weeks/`). Also run the Google sync in `ms-people` if connected. In short:
1. Compare the planned hours in `04-time/168-budget.md` with the week as lived (calendar + journals).
2. Show the gaps by category, e.g. "Work 71h vs 53h planned; family 2h vs 8h".
3. Ask whether this is a deliberate season trade-off ("season of war") or drift.
4. Propose next week's blocks. Draft calendar changes only if asked.

## Monthly people check (1st of month)

1. List people overdue for their circle (weekly 7d, monthly 31d, quarterly 92d, yearly 365d), and birthdays next month.
2. For each, propose one action with a draft message, a date and, if it fits, a favourite place from `11-lifestyle/favourite-places.md`.
3. Flag relationships whose time or money spend is above or below what the person planned.

## Quarterly season audit

1. Ask the person to re-score all 12 pillars (1 to 10); write to each README `score`.
2. Compare with milestones and the north star. What moved, what stalled, which upstream pillar explains the stall.
3. Re-check goals: which still fit this season, which should change. Update `north-star.md` only with the person's yes.
4. Update `00-core/current-season.md`: focus for next quarter, `review_by` date.

## Yearly reset

The quarterly audit plus: re-take personality tests, refresh `year-plan.md`, review the year's decision log and story bank, and ask whether the season has changed.

## Scheduled jobs (shipped with the profile)

Each job is a tiny no-agent trigger script in `$HERMES_HOME/scripts/` that prints one line. Cron delivers that line into this profile's Bot Chat (`--deliver bot-chat:monosapiens`), where the clone wakes, sees `[Mono Sapiens · <rhythm>]`, and runs the rhythm as a normal conversation the person can reply to. No model is spent on the trigger itself.

| Name | Schedule (profile timezone) | Script |
|---|---|---|
| ms-morning-brief | `30 7 * * *` | ms_morning_brief.py |
| ms-evening-journal | `0 21 * * *` | ms_evening_journal.py (sweep + journal) |
| ms-weekly-168 | `0 18 * * 0` | ms_weekly_168.py |
| ms-monthly-people | `0 9 1 * *` | ms_monthly_people.py |
| ms-quarterly-audit | `0 10 1 1,4,7,10 *` | ms_quarterly_audit.py |

When a Bot Chat message starts with `[Mono Sapiens · …]` and is marked as a cron output, treat it as the person's standing request for that rhythm: run it, don't summarise the trigger. Distributions install these jobs paused; the person turns on the ones they want (`hermes cron resume <name>`). To move delivery to Telegram later, edit the job's `--deliver`.
