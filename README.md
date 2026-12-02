# Mono Sapiens

**A digital clone of one person, built on [Hermes Agent](https://hermes-agent.nousresearch.com).**

Mono Sapiens learns who you are across the 12 pillars of life, keeps that knowledge in plain files on your own computer, and does your follow-through for you: a morning brief, an evening journal, a weekly time review, people to reach, decisions due, and a dashboard of your whole life in the style you like.

It is not a chatbot and not a "second brain" that only stores notes. It is a chief of staff that knows you, files everything you tell it, and drafts the next step. It never sends, books, signs or deletes anything without your yes.

![Garden dashboard](docs/images/dashboard-garden.jpg)

---

## What it does

| | |
|---|---|
| **Knows you** | A guided onboarding (30-minute quick start, then 2 questions a night) builds your profile across 12 pillars: your north star, life story, health, time, people, work, money and more. |
| **Files everything** | Anything you say in chat, on Telegram or in a voice note is sorted into the right pillars: a person you met updates their card, an opportunity becomes a deal card, a feeling goes into today's journal. |
| **Runs your rhythms** | Morning brief (07:30), evening journal with a sweep for anything missed (21:00), weekly 168-hour review (Sunday), monthly people check, quarterly season audit. |
| **Watches your time** | Reads Google Calendar, tags every event by pillar and business, and compares your real week with your planned 168 hours. |
| **Keeps your Rolodex** | Person cards with family, work, interests and dreams; "last met" updated from your calendar and email; birthday and reconnect nudges with a draft message. |
| **Thinks with you** | Deal cards for every opportunity (context, budget, authority, need, timeline), a decision log, and frameworks like the 168-hour week, gifting and skill stacking, and AIOO. |
| **Shows you your life** | Ten dashboard styles from the same data, from a calm daily note to an RPG character sheet. |
| **Stays private** | Your life data lives in your own vault (`~/monosapiens`) as markdown files. This repo contains no personal data, and the dashboards load nothing from the internet. |

### The 12 pillars

Life runs as a flywheel: each pillar feeds the next.

| # | Pillar | Gives | # | Pillar | Gives |
|---|---|---|---|---|---|
| 01 | Faith & Inner Compass | direction | 07 | Career & Profession | credibility |
| 02 | Identity & Life Vision | clarity | 08 | Branding & Authority | visibility |
| 03 | Health & Longevity | capacity | 09 | Work & Opportunity | opportunity |
| 04 | Time & Energy | allocation | 10 | Finance & Wealth | resources |
| 05 | People & Relationships | access | 11 | Lifestyle & Fulfilment | fulfilment |
| 06 | Learning & Development | skill | 12 | Legacy & Stewardship | meaning |

### Where you talk to it

The Hermes desktop app, the terminal, and Telegram. Every door reads and writes the same vault, so what you tell it in one place is known everywhere.

---

## Dashboards

Ten styles, all generated from the same vault. Pick one as your default by telling your clone *"use the Quest dashboard"*, or switch freely in the desktop app. Screenshots use sample data for a fictional person.

### Garden
Each pillar is a plant that grows with its score and wilts when neglected. The sky follows your local time of day.

![Garden](docs/images/dashboard-garden.jpg)

### Quest
Your life as an RPG character sheet: a class from your strongest pillars, level and XP, stats, quests from your milestones, buffs, debuffs and achievements.

![Quest](docs/images/dashboard-quest.jpg)

### Vision Board
Your north star declarations as an art wall, with the next milestones pinned below.

![Vision Board](docs/images/dashboard-vision.jpg)

### Journey
A road from today to your north star, milestones placed by date, and your journal energy as the terrain.

![Journey](docs/images/dashboard-journey.jpg)

### Constellation
Your life as a star map: you at the centre, the 12 pillars around you, and people, deals, milestones and goals linked to the pillar they belong to.

![Constellation](docs/images/dashboard-constellation.jpg)

### Command Center
A dense control room: every number at once, with your 168-hour gaps highlighted.

![Command Center](docs/images/dashboard-command.jpg)

### Flywheel
The 12 pillars as one wheel: wedge size is your score, the outer ring is onboarding progress.

![Flywheel](docs/images/dashboard-wheel.jpg)

### More styles

| Today | Scorecard | Broadsheet |
|---|---|---|
| ![Today](docs/images/dashboard-today.jpg) | ![Scorecard](docs/images/dashboard-scorecard.jpg) | ![Broadsheet](docs/images/dashboard-broadsheet.jpg) |
| A calm morning note: the one thing, people to reach, decisions due, energy. | A printable report card with a grade and a note per pillar. | Your life as this morning's newspaper. |

---

## Install

Requires [Hermes Agent](https://hermes-agent.nousresearch.com) 0.23 or later.

```bash
hermes profile install github.com/twiss-io/monosapiens --alias
```

Then open the **monosapiens** profile in the Hermes desktop app (or run `monosapiens chat`) and say **"set me up"**.

Setup (~15 minutes) creates your vault, sets your timezone, connects Telegram and Google Calendar/Gmail (both optional) and turns on the check-ins you want. Then it offers the onboarding quick start: about 30 minutes for the basics and your top two pillars, then 2 questions a night.

Scheduled check-ins arrive paused, and only run while the computer hosting your clone is awake.

### Desktop app page (optional)

Adds a **Mono Sapiens** page to the Hermes sidebar with a style picker:

```bash
mkdir -p ~/.hermes/desktop-plugins/monosapiens
cp extras/desktop-plugin/monosapiens/plugin.js ~/.hermes/desktop-plugins/monosapiens/
```

Then ⌘K → **Reload desktop plugins**, open the page and choose your vault folder (`~/monosapiens`).

## Update

```bash
hermes profile update monosapiens
```

Updates replace the clone's personality, skills, scripts and job definitions. They never touch your vault, memory, chats, keys or model settings. If a new version changes the vault structure, the clone backs up first and asks before migrating.

---

## What's inside

| Path | Purpose |
|---|---|
| `SOUL.md` | Who the clone is: how it thinks, works and speaks, and its privacy rules |
| `skills/monosapiens/ms-setup` | First-run setup: vault, timezone, Telegram, Google, check-ins |
| `skills/monosapiens/ms-onboarding` | Quick start, nightly drip and deep sessions; ~140 questions across 4 rounds |
| `skills/monosapiens/ms-capture` | Files anything you share into the right pillars |
| `skills/monosapiens/ms-rhythms` | Morning brief, evening journal + capture sweep, weekly 168, monthly people, quarterly audit |
| `skills/monosapiens/ms-time` | Calendar tagging, 168-hour week actual vs plan, meeting template, invite drafts |
| `skills/monosapiens/ms-people` | Rolodex cards, last-met sync from Google, nudges, birthdays, gatherings |
| `skills/monosapiens/ms-frameworks` | 168-hour week, Rolodex (FORM-HD), deal cards, gifting & stacking, AIOO, cash-flow tiers |
| `skills/monosapiens/ms-vault` | Vault layout, filing rules, migrations, vault setup and dashboard builder |
| `skills/monosapiens/ms-vault/dashboards/` | The 10 dashboard templates, their data contract and sample data |
| `scripts/` + `cron/jobs.json` | Triggers for the scheduled check-ins |
| `extras/desktop-plugin/` | Optional Hermes desktop page |
| `docs/images/` | Screenshots for this README |

### The vault

```
~/monosapiens/
├── 00-core/                 profile · north star · life story · current season
├── 01-faith/ … 12-legacy/   one folder per pillar
├── journal/                 daily entries
├── inbox/                   anything not yet sorted
└── dashboard/               generated dashboards (index.html, gallery.html, one file per style)
```

Plain markdown with simple frontmatter, so it also opens as an [Obsidian](https://obsidian.md) vault.
