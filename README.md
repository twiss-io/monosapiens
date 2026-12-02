# Mono Sapiens

A 12-pillar digital clone (life OS) for one person, built on [Hermes Agent](https://hermes-agent.nousresearch.com).

This repo is a Hermes **profile distribution**. It contains the clone's personality, skills, scheduled check-ins and dashboard builder. It contains **no personal data**: each person's life data lives in their own vault (`~/monosapiens`) on their own machine and never goes in this repo.

## Install

```bash
hermes profile install github.com/twiss-io/monosapiens --alias
monosapiens chat        # then say: "set up my vault" and "let's do onboarding"
```

Scheduled check-ins arrive paused. Turn on the ones you want:

```bash
monosapiens cron list
monosapiens cron resume ms-morning-brief
```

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
| `skills/monosapiens/ms-onboarding` | 4-round onboarding, ~150 questions |
| `skills/monosapiens/ms-capture` | Files anything you share into the right pillars |
| `skills/monosapiens/ms-rhythms` | Morning brief, evening journal + capture sweep, weekly 168, monthly people, quarterly audit |
| `skills/monosapiens/ms-frameworks` | 168-hour week, Rolodex (FORM-HD), deal cards, gifting & stacking, AIOO, cash-flow tiers |
| `scripts/` + `cron/jobs.json` | Triggers for the scheduled check-ins (delivered to the profile's Bot Chat) |

## Not yet included

- The in-app desktop dashboard page (to be packaged as a plugin).
