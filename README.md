# Mono Sapiens

**A private digital clone of one person: a 12-pillar life OS and AI chief of staff that runs on your own computer, built on [Hermes Agent](https://hermes-agent.nousresearch.com).**

Mono Sapiens learns who you are across the 12 pillars of life and keeps that knowledge in plain files you own. Then it does the follow-through for you: a morning brief, an evening journal, a weekly review of your 168 hours, people to reach, decisions due, and a dashboard of your whole life.

It never sends, books, signs or deletes anything without your yes.

![Garden dashboard](docs/images/dashboard-garden.jpg)

## Contents

1. [Why Mono Sapiens](#why-mono-sapiens)
2. [What it does](#what-it-does)
3. [How it works](#how-it-works)
4. [The 12 pillars](#the-12-pillars)
5. [Dashboards](#dashboards)
6. [Run it locally](#run-it-locally)
7. [Privacy and safety](#privacy-and-safety)
8. [Project structure](#project-structure)
9. [Developing Mono Sapiens](#developing-mono-sapiens)
10. [Keywords](#keywords)

---

## Why Mono Sapiens

**AI assistants forget you.** Every new chat starts from zero. You explain your goals, your family, your business and your constraints again and again, and the advice stays generic because the assistant does not know your life.

**Life and work are split across tools.** Company AI cannot see your personal life, personal AI cannot see your work, and nothing connects your health, your calendar, your relationships and your money into one picture. Decisions in one area quietly cost you in another.

**Frameworks need follow-through.** Most people who learn a life strategy (a north star, a 168-hour week, a Rolodex) never apply it after the workshop. The missing piece is not knowledge. It is someone who reminds, asks, files and drafts every day.

Mono Sapiens closes those gaps:

- **It remembers you.** Everything it learns is written to your vault, so day 100 is far more useful than day 1.
- **It sees the whole person.** All 12 pillars live in one place, so it can tell you that your work hours are eating your health, or that the person you met last week fits a deal you are weighing.
- **It acts on a rhythm.** It comes to you each morning, evening, week, month and quarter, instead of waiting to be asked.
- **It stays yours.** Your life data is plain markdown on your own computer. You can read it, move it, back it up or delete it at any time.

---

## What it does

| Capability | What happens |
|---|---|
| **Knows you** | A guided onboarding builds your profile across 12 pillars: north star, life story, health, time, people, work, money and more. A 30-minute quick start, then 2 questions a night. |
| **Files everything** | Anything you say in chat, on Telegram or in a voice note is sorted into the right pillars. A person you met updates their card, an opportunity becomes a deal card, a feeling goes into today's journal. |
| **Runs your rhythms** | Morning brief (07:30), evening journal with a sweep for anything missed (21:00), weekly 168-hour review (Sunday 18:00), monthly people check, quarterly season audit. |
| **Watches your time** | Reads Google Calendar, tags each event by pillar, and compares your real week with your planned 168 hours. |
| **Keeps your Rolodex** | Person cards with family, work, interests and dreams. "Last met" updates from calendar and email, with birthday and reconnect nudges and a draft message ready. |
| **Thinks with you** | Deal cards for each opportunity (context, budget, authority, need, timeline), a decision log, and frameworks such as the 168-hour week, gifting and skill stacking, and AIOO. |
| **Shows you your life** | Ten dashboard styles from the same data, from a calm daily note to an RPG character sheet. |
| **Drafts, never sends** | Messages, invites and replies are drafted for you to approve. Nothing leaves without your yes. |

---

## How it works

Mono Sapiens is a Hermes **profile distribution**: a packaged agent with its own personality (`SOUL.md`), skills, scheduled jobs and scripts. Installing it creates a separate `monosapiens` profile next to your other Hermes agents, plus a vault folder for your data.

```mermaid
flowchart LR
    subgraph Doors["Where you talk to it"]
        A[Hermes desktop app]
        B[Terminal]
        C[Telegram]
    end
    subgraph Clone["monosapiens profile"]
        S[SOUL.md<br/>personality and rules]
        K[Skills<br/>setup · onboarding · capture<br/>rhythms · time · people<br/>frameworks · vault]
        J[Scheduled check-ins]
    end
    subgraph Vault["~/monosapiens (your data)"]
        V[00-core + 12 pillar folders<br/>journal · inbox]
        D[dashboard/*.html]
    end
    G[Google Calendar and Gmail<br/>optional]
    A & B & C --> Clone
    J --> Clone
    Clone <--> V
    G --> Clone
    V --> D
```

### The parts

| Part | Role |
|---|---|
| **Profile** | The agent itself. It has its own memory, chats, settings and keys, separate from your other Hermes profiles. |
| **SOUL.md** | Who the clone is: how it thinks, speaks and works, and the rules it never breaks (draft, don't send; ask before acting; keep data local). |
| **Skills** | Step-by-step playbooks the clone loads when a task needs them, such as onboarding, filing, the weekly review or a people nudge. |
| **Vault** | `~/monosapiens`, a folder of markdown files. It is the clone's long-term memory of your life and the single source for every dashboard. |
| **Check-ins** | Five scheduled jobs. A small script wakes the clone at the right time, and it messages you in its chat (and on Telegram if connected). |
| **Dashboards** | HTML pages built from the vault. They run offline in any browser or inside the desktop app. |

### A day with Mono Sapiens

1. **07:30, morning brief.** Today's calendar tagged by pillar, people worth a message, decisions due, and one suggested move for the day.
2. **During the day.** You mention a meeting, an idea or a worry. The clone files it: person card updated, deal card created, journal note added.
3. **21:00, evening journal.** A few short questions about energy and wins, a sweep of anything said today that was not filed, and two onboarding questions while it is still learning you.
4. **Sunday, weekly 168.** Your real week against your planned 168 hours, with gaps called out and a plan for next week.
5. **Monthly and quarterly.** A people check (who you have drifted from), then a season audit across all 12 pillars.

### Getting to know you

Onboarding is short on purpose:

1. **Setup** (~15 minutes): vault, timezone, Telegram, Google, check-ins.
2. **Quick start** (~30 minutes): the basics plus your two most important pillars.
3. **Nightly drip:** 2 questions each evening until the profile is complete.
4. **Deep sessions:** a full sitting on one pillar, whenever you ask.

The full question bank is about 140 questions across 4 rounds. You never have to answer them in one go.

---

## The 12 pillars

Life runs as a flywheel. Each pillar gives something that feeds the next, so a weak pillar is often best fixed by looking one step upstream.

| # | Pillar | Gives | # | Pillar | Gives |
|---|---|---|---|---|---|
| 01 | Faith & Inner Compass | direction | 07 | Career & Profession | credibility |
| 02 | Identity & Life Vision | clarity | 08 | Branding & Authority | visibility |
| 03 | Health & Longevity | capacity | 09 | Work & Opportunity | opportunity |
| 04 | Time & Energy | allocation | 10 | Finance & Wealth | resources |
| 05 | People & Relationships | access | 11 | Lifestyle & Fulfilment | fulfilment |
| 06 | Learning & Development | skill | 12 | Legacy & Stewardship | meaning |

---

## Dashboards

Ten styles, all generated from the same vault. Choose a default by telling your clone *"use the Quest dashboard"*, or switch freely in the desktop app. Every style shows a friendly empty state on a fresh vault and fills in as you go. The screenshots use sample data for a fictional person.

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

## Run it locally

Everything runs on your own computer: the agent, the schedule, the vault and the dashboards. The only outside calls are to the AI model you choose in Hermes, plus Telegram and Google if you connect them.

### 1. Prerequisites

| Need | Notes |
|---|---|
| [Hermes Agent](https://hermes-agent.nousresearch.com) 0.23 or later | Desktop app or CLI, with a model provider set up |
| Python 3 | For the vault and dashboard scripts (already present on macOS) |
| GitHub access to this repo | It is private; ask to be added |
| Telegram *(optional)* | Briefs and chat on your phone |
| Google account *(optional)* | Calendar and Gmail for the time review and "last met" |

### 2. Install

From GitHub:

```bash
hermes profile install github.com/twiss-io/monosapiens --alias
```

Or from a local clone, which is useful while developing:

```bash
git clone https://github.com/twiss-io/monosapiens.git ~/dev/monosapiens
hermes profile install ~/dev/monosapiens --alias
```

`--alias` adds a `monosapiens` shell command. Use `--name <name>` to install a second copy for testing.

### 3. First run

Open the **monosapiens** profile in the Hermes desktop app, or run:

```bash
monosapiens chat
```

Say **"set me up"**. The clone creates your vault at `~/monosapiens`, sets your timezone, walks you through Telegram and Google (both optional), and asks which check-ins you want. Then it offers the onboarding quick start.

To connect Telegram from the desktop app: **Messaging → Telegram → Create with QR**.

### 4. Scheduled check-ins

Check-ins are run by the Hermes gateway, so they fire only while the computer is **awake** and the gateway is running. A sleeping laptop skips them. For check-ins that never miss, run Mono Sapiens on an always-on machine.

```bash
hermes -p monosapiens cron status        # is the scheduler running?
hermes -p monosapiens cron list          # jobs, IDs, next run
hermes -p monosapiens cron resume <id>   # turn a job on
hermes -p monosapiens cron pause <id>    # turn a job off
```

| Job | When |
|---|---|
| `ms-morning-brief` | Daily 07:30 |
| `ms-evening-journal` | Daily 21:00 |
| `ms-weekly-168` | Sunday 18:00 |
| `ms-monthly-people` | 1st of the month, 09:00 |
| `ms-quarterly-audit` | 1 Jan, Apr, Jul, Oct, 10:00 |

On a fresh install the jobs arrive paused. Setup turns on the ones you choose.

### 5. Dashboards

The clone rebuilds the dashboards when your vault changes. To build and open them yourself:

```bash
python3 ~/monosapiens/.system/build_dashboard.py
open ~/monosapiens/dashboard/gallery.html     # all 10 styles side by side
open ~/monosapiens/dashboard/index.html       # your default style
```

### 6. Desktop app page *(optional)*

Adds a **Mono Sapiens** page to the Hermes sidebar, with a picker for all 10 styles:

```bash
mkdir -p ~/.hermes/desktop-plugins/monosapiens
cp extras/desktop-plugin/monosapiens/plugin.js ~/.hermes/desktop-plugins/monosapiens/
```

Then press ⌘K, run **Reload desktop plugins**, open the page and choose your vault folder (`~/monosapiens`). The page can only read the folder you grant, and you can revoke it any time.

### 7. Update

```bash
hermes profile update monosapiens
```

Updates replace the clone's personality, skills, scripts and job definitions. They never touch your vault, memory, chats, keys or model settings. If a new version changes the vault structure, the clone backs up first and asks before migrating.

### 8. Uninstall

```bash
hermes profile delete monosapiens
```

This removes the agent only. Your vault at `~/monosapiens` stays until you delete it yourself.

---

## Privacy and safety

- **Your data stays on your computer.** The vault is plain markdown in `~/monosapiens`. This repo holds no personal data, and its `.gitignore` is an allowlist, so keys, memory, chats and the vault cannot be committed.
- **Dashboards are offline.** No web fonts, scripts, images or analytics are loaded from the internet.
- **Drafts, not actions.** The clone drafts messages, invites and replies. It sends, books, signs or deletes only after you say yes.
- **Optional connections.** Telegram and Google are off until you connect them, and you can disconnect them at any time.
- **Model provider.** Conversations go to the AI model provider you choose in Hermes. Choose a provider whose data terms suit you.

---

## Project structure

| Path | Purpose |
|---|---|
| `distribution.yaml` | Package manifest: name, version, Hermes version, optional settings |
| `SOUL.md` | Who the clone is: how it thinks, works and speaks, and its privacy rules |
| `skills/monosapiens/ms-setup` | First-run setup: vault, timezone, Telegram, Google, check-ins |
| `skills/monosapiens/ms-onboarding` | Quick start, nightly drip and deep sessions; ~140 questions across 4 rounds |
| `skills/monosapiens/ms-capture` | Files anything you share into the right pillars |
| `skills/monosapiens/ms-rhythms` | Morning brief, evening journal and capture sweep, weekly 168, monthly people, quarterly audit |
| `skills/monosapiens/ms-time` | Calendar tagging, 168-hour week actual vs plan, meeting template, invite drafts |
| `skills/monosapiens/ms-people` | Rolodex cards, last-met sync from Google, nudges, birthdays, gatherings |
| `skills/monosapiens/ms-frameworks` | 168-hour week, Rolodex (FORM-HD), deal cards, gifting & stacking, AIOO, cash-flow tiers |
| `skills/monosapiens/ms-vault` | Vault layout, filing rules, migrations, `init_vault.py`, `build_dashboard.py` |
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
├── dashboard/               generated dashboards (index.html, gallery.html, one per style)
└── .system/                 scripts, templates, migrations and backups (managed by the clone)
```

Plain markdown with simple frontmatter, so it also opens as an [Obsidian](https://obsidian.md) vault.

---

## Developing Mono Sapiens

### Try changes on a test profile

```bash
cd ~/dev/monosapiens
hermes profile install . --name mstest -y
mstest chat
hermes profile delete mstest -y      # when done
```

### Work on dashboards

Each style is one self-contained HTML file in `skills/monosapiens/ms-vault/dashboards/`. `CONTRACT.md` there sets the rules (offline only, escape all text, handle empty vaults, responsive, under ~45 KB) and the data shape.

```bash
cd skills/monosapiens/ms-vault/dashboards
python3 preview.py --data sample     # rich sample person
python3 preview.py --data empty      # fresh vault
```

To test against a real vault:

```bash
python3 skills/monosapiens/ms-vault/scripts/init_vault.py --vault /tmp/ms-test
python3 skills/monosapiens/ms-vault/scripts/build_dashboard.py --vault /tmp/ms-test
```

### Release

1. Bump `version` in `distribution.yaml`.
2. Commit, tag (`git tag v0.x.0`) and push with `--tags`.
3. Users get it with `hermes profile update monosapiens`.

---

## Keywords

| Term | Meaning |
|---|---|
| **Mono Sapiens** | A digital clone of one person: an agent that knows your life and acts on your behalf, with your approval. |
| **Life OS** | A system for running your whole life with the same care as a business: goals, time, people, money, health. |
| **12 pillars** | The areas of life the clone tracks, from Faith to Legacy. |
| **Flywheel** | The idea that each pillar feeds the next, so progress compounds. |
| **North star** | Your long-term declarations of who you will be and what you will build. |
| **Season** | The current chapter of your life, with up to 5 focus items. Reviewed each quarter. |
| **Vault** | `~/monosapiens`, the folder of markdown files holding everything the clone knows about you. |
| **168-hour week** | Planning all 168 hours of the week across the pillars, then comparing plan with reality. |
| **Rolodex** | Your people, sorted into circles (weekly, monthly, quarterly, yearly, archive) with "last met" dates. |
| **FORM-HD** | What to know about a person: Family, Occupation, Recreation, Money, Health, Dreams. |
| **Deal card** | One page per opportunity: context, budget, authority, need, timeline, decide-by date. |
| **AIOO** | Action, Input, Output, Outcome: define the outcome, work back to the outputs, then choose the actions. |
| **Rhythms** | The scheduled check-ins: daily, weekly, monthly, quarterly. |
| **Capture** | Filing anything you say into the right place in the vault. |
| **Drip** | Two onboarding questions each evening instead of one long questionnaire. |
| **Profile** | A separate Hermes agent with its own memory, skills, settings and chats. |
| **Profile distribution** | A profile packaged in git so it can be installed and updated with one command. |
| **Skill** | A playbook the agent loads when a task calls for it. |
| **Gateway** | The Hermes background service that runs scheduled jobs and connects Telegram. |

---

*Mono Sapiens is built by Excel Partners on Hermes Agent. Proprietary; not for redistribution.*
