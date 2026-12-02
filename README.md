# Mono Sapiens

A 12-pillar digital clone (life OS) for one person, built on [Hermes Agent](https://hermes-agent.nousresearch.com).

This repo is a Hermes **profile distribution**. It contains the clone's personality, skills, scheduled check-ins and dashboard builder. It contains **no personal data**: each person's life data lives in their own vault (`~/monosapiens`) on their own machine and never goes in this repo.

## Install

```bash
hermes profile install github.com/twiss-io/monosapiens --alias
monosapiens chat        # then say: "set me up"
```

Setup (`ms-setup`, ~15 min) creates your vault, sets your timezone, connects Telegram and Google Calendar/Gmail (both optional), and turns on the check-ins you want. Then it offers the onboarding quick start: ~30 minutes for the basics and your top two pillars, then 2 questions a night.

## Update

```bash
hermes profile update monosapiens
```

Replaces `SOUL.md`, the `monosapiens` skills, scripts and job definitions. Never touches your vault, memory, chats, keys or model settings. If the vault structure changed, the clone backs up and asks before migrating.

## What's inside

| Path | Purpose |
|---|---|
| `SOUL.md` | How the clone thinks and behaves |
| `skills/monosapiens/ms-vault` | Vault layout, filing rules, migrations, `init_vault.py`, `build_dashboard.py` |
| `skills/monosapiens/ms-setup` | First-run setup: vault, timezone, Telegram, Google, check-ins |
| `skills/monosapiens/ms-onboarding` | Quick start, nightly drip, deep sessions; ~140 questions |
| `skills/monosapiens/ms-time` | Calendar tagging, 168-hour week actual vs plan, meeting template, invite drafts |
| `skills/monosapiens/ms-people` | Rolodex cards, last-met sync from Google, nudges, birthdays, gatherings |
| `skills/monosapiens/ms-capture` | Files anything you share into the right pillars |
| `skills/monosapiens/ms-rhythms` | Morning brief, evening journal + capture sweep + onboarding drip, weekly 168, monthly people, quarterly audit |
| `skills/monosapiens/ms-frameworks` | 168-hour week, Rolodex (FORM-HD), deal cards, gifting & stacking, AIOO, cash-flow tiers |
| `scripts/` + `cron/jobs.json` | Triggers for the scheduled check-ins (delivered to the profile's Bot Chat) |

## Dashboards

Ten styles, all built from the same vault data, fully offline: **Flywheel, Command Center, Today, Constellation, Journey, Vision Board, Scorecard, Quest, Garden, Broadsheet**. Open `~/monosapiens/dashboard/gallery.html` to see them side by side, then tell your clone which one to use as your default.

## Desktop app page (optional)

`extras/desktop-plugin/monosapiens/plugin.js` adds a **Mono Sapiens** page to the Hermes desktop sidebar with a style picker. Install it once:

```bash
mkdir -p ~/.hermes/desktop-plugins/monosapiens
cp extras/desktop-plugin/monosapiens/plugin.js ~/.hermes/desktop-plugins/monosapiens/
```

Then ⌘K → "Reload desktop plugins", open the page and choose your vault folder.
