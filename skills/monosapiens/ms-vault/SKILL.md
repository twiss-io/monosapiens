---
name: ms-vault
description: "Use for any Mono Sapiens vault read or write. Paths, rules, migrations."
version: 1.0.0
metadata:
  hermes:
    tags: [monosapiens, vault, life-os]
---

# Mono Sapiens vault

The vault is the clone's memory. Everything personal lives here, never in skills, SOUL.md or Hermes memory.

## Location

`VAULT = ${MONOSAPIENS_VAULT:-~/monosapiens}`. Use read_file / write_file / patch on these files. Never search the whole disk.

## Layout

```
vault.yaml                 structure version (see Migrations)
Home.md                    index (Obsidian start page)
00-core/                   profile.md (alias, timezone, setup + onboarding status) · north-star.md · root.md · current-season.md
01-faith/ … 12-legacy/     one folder per pillar
  README.md                pillar card: frontmatter score, onboarding_answered/total, updated
  onboarding.md            onboarding Q&A for that pillar
  <notes>.md               the pillar's working notes
05-people/people/<slug>.md one card per person (copy _template.md)
09-work/deals/<slug>.md    one deal card per opportunity (copy _template.md)
02-identity/story-bank/    one story per file
02-identity/milestones.md  checkbox list: - [ ] Text (pillar: 10, target: 2027-06)
04-time/168-budget.md      frontmatter `hours:` map, must total 168
04-time/tags.md            calendar tagging rules (categories, businesses)
04-time/weeks/YYYY-Www.md  weekly review: planned, actual, by_business
journal/YYYY/YYYY-MM-DD.md daily entries, frontmatter: type: journal, energy: 1-10, pillars: [..]
inbox/                     anything not yet sorted
dashboard/index.html       generated; never edit by hand
.system/                   init_vault.py, build_dashboard.py, backups/, migrations/
```

Pillar folders: 01-faith, 02-identity, 03-health, 04-time, 05-people, 06-learning, 07-career, 08-brand, 09-work, 10-finance, 11-lifestyle, 12-legacy.

## Writing rules

1. Every note has YAML frontmatter with at least `type` and `updated: YYYY-MM-DD`. Update `updated` when you change a note, and update `updated` in that pillar's README.md too.
2. Append, don't overwrite. Logs and meeting notes go newest at the top under a dated heading. Never delete the person's words; move outdated lines under `## History`.
3. Link related notes with Obsidian links: `[[05-people/people/chris-tan]]`. A note that touches several pillars links to each.
4. File slugs: lowercase, hyphens, no dates in people/deal slugs (`chris-tan.md`, `aia-partnership.md`).
5. Sensitive files carry `sensitivity: private`. Never store IC numbers, account or card numbers, or passwords anywhere in the vault.
6. When unsure where something goes, put it in `inbox/` with a one-line note and ask later.
7. After any change, rebuild the dashboard:
   `python3 ~/monosapiens/.system/build_dashboard.py`

## Dashboards (10 styles)

`build_dashboard.py` renders every style into `dashboard/<id>.html`, the person's default into `dashboard/index.html`, plus `dashboard/gallery.html` (all styles side by side) and `dashboard/data.json`.

| id | Name | For people who… |
|---|---|---|
| wheel | Flywheel | think in the 12-pillar wheel |
| command | Command Center | want every number at once |
| today | Today | want a calm daily front door |
| constellation | Constellation | think in connected ideas |
| journey | Journey | are motivated by progress toward a goal |
| vision | Vision Board | are driven by their declarations |
| scorecard | Scorecard | like a printable report card |
| quest | Quest | want to gamify life (XP, quests, stats) |
| garden | Garden | want something gentle and organic |
| broadsheet | Broadsheet | like reading their life as a newspaper |

- To change the default: set `dashboard: <id>` in `00-core/profile.md`, rebuild, and tell them where it is. Suggest the gallery if they are unsure.
- In the Hermes desktop app, the Mono Sapiens sidebar page has a View picker; it changes only that app view, not the default.
- Templates live in `skills/monosapiens/ms-vault/dashboards/` (contract in `CONTRACT.md`). Never edit generated files in `dashboard/`.

## Setting up a new vault

`python3 $HERMES_HOME/skills/monosapiens/ms-vault/scripts/init_vault.py` (on this machine `~/.hermes/profiles/monosapiens/skills/...`) creates any missing folders and files and refreshes the vault's copy of the tools in `.system/`. It never overwrites the person's notes, so it is safe to re-run, and it should be re-run after every Mono Sapiens update so the dashboard builder stays current.

## Migrations (run on the first conversation after a Mono Sapiens update)

1. Read `vault.yaml` → `vault_version`. The current code version is `1.0`.
2. If they match, stop.
3. If the vault is older, list the migration notes in `.system/migrations/` from the vault version up to the current one (e.g. `1.0-to-1.1.md`). Each describes the folder renames, new files and moves.
4. Back up first: `cp -R ~/monosapiens ~/monosapiens/.system/backups/vault-<old>-<timestamp>` excluding `.system` (use `rsync -a --exclude .system`).
5. Show the person the planned changes in plain words and wait for their yes.
6. Apply the changes, fix broken `[[links]]`, run `init_vault.py` to add any new standard files, set `vault_version` and `last_migrated` in `vault.yaml`, and rebuild the dashboard.
7. Never run a migration silently, and never delete a file during a migration; move it instead.

## Pitfalls

- The dashboard reads frontmatter. A broken YAML block hides that note's data; keep frontmatter simple (`key: value`, lists as `[a, b]`).
- Do not put personal facts in this skill or in SOUL.md. Updates replace both.
