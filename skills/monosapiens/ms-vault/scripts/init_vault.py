#!/usr/bin/env python3
"""Create (or top up) a Mono Sapiens vault.

Safe to re-run: it only creates folders and files that do not exist yet.
It never overwrites a file the person has written.

    python3 init_vault.py [--vault ~/monosapiens]
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path

VAULT_VERSION = "1.0"  # additive changes (new files/fields) do not bump this
TODAY = dt.date.today().isoformat()

PILLARS = [
    {
        "id": "01", "slug": "faith", "title": "Faith & Inner Compass", "gives": "direction",
        "governs": "What you believe, why you are here, and the practices that keep you centred: prayer, meditation, reflection, inner review.",
        "notes": {
            "practices.md": "Daily and weekly practices (prayer, scripture, meditation, review). What you do, when, and how it is going.",
            "prayer-and-reflection-log.md": "Running log of prayer requests, answered prayers and reflections. Newest at the top.",
            "metaphysics-profile.md": "OPTIONAL. Birth data and chart readings (Bazi, Zi Wei Dou Shu, numerology, astrology). Used only for risk and timing awareness, never as the anchor.",
        },
        "private": ["metaphysics-profile.md"],
    },
    {
        "id": "02", "slug": "identity", "title": "Identity & Life Vision", "gives": "clarity",
        "governs": "Who you are (personality, values, story) and where you are going (vision, missions, milestones).",
        "notes": {
            "personality-profile.md": "MBTI, DISC, Enneagram and similar results, with the date taken. Re-take each season and keep the history.",
            "values-and-purpose.md": "Core values, life purpose, mission statements.",
            "vision-board.md": "The picture of your life when the north star is real. Itemised, written as declarations.",
            "milestones.md": "Missions broken into milestones. Use checkboxes: `- [ ] Text (pillar: 10, target: 2027-06)`.",
            "life-seasons.md": "Your life seasons so far (relationship arc, career arc, major events) and the season you are in now.",
        },
        "folders": ["story-bank"],
    },
    {
        "id": "03", "slug": "health", "title": "Health & Longevity", "gives": "capacity",
        "governs": "Body and mind: tests and diagnostics, air, water, food and nutrition, supplements, strength and mobility, looks, mental wellness, sleep.",
        "notes": {
            "health-baseline.md": "Conditions, injuries, medication, family history, current numbers (weight, blood pressure, etc.).",
            "goals-and-plan.md": "Health goals for this season and the current workout, diet and sleep plan.",
        },
        "folders": ["tests", "logs"],
        "private": ["health-baseline.md"],
    },
    {
        "id": "04", "slug": "time", "title": "Time & Energy", "gives": "allocation",
        "governs": "How the 168 hours of every week are spent: yearly commitments, quarterly reserves, weekly blocks, time boxing, energy drainers and chargers.",
        "notes": {
            "year-plan.md": "Key dates for the year: birthdays, holidays, trips, commitments that cannot move.",
            "weekly-template.md": "Your standard week as time blocks (which day for which business, standing dinners, church, etc.).",
            "energy-map.md": "What drains you and what recharges you. People, tasks, times of day.",
        },
    },
    {
        "id": "05", "slug": "people", "title": "People & Relationships", "gives": "access",
        "governs": "Your Rolodex: family, friends, partners, clients. Circles, how often you meet, what each relationship needs, and what you know about each person.",
        "notes": {
            "circles.md": "Who is in which circle (weekly, monthly, quarterly, yearly, archive) and why.",
        },
        "folders": ["people"],
    },
    {
        "id": "06", "slug": "learning", "title": "Learning & Development", "gives": "skill",
        "governs": "Education, exposure, experience and evidence. Your gifting, your skill stack, what to learn next, and your library of books, courses and saved content.",
        "notes": {
            "gifting-and-stack.md": "What comes easier to you than to others (gifting), and the up/down-stream and vertical skills stacked on it.",
            "skills-inventory.md": "Skills with level and evidence (projects, certifications, results).",
            "learning-queue.md": "What to learn next and why. Courses, books, mentors.",
        },
        "folders": ["library"],
    },
    {
        "id": "07", "slug": "career", "title": "Career & Profession", "gives": "credibility",
        "governs": "Your professional record and path: resume, roles, clients served, references and testimonials, and where your career should go next.",
        "notes": {
            "resume-master.md": "The full master resume with every role, including ones that never go on LinkedIn.",
            "references-and-testimonials.md": "Who will vouch for you, and what they have said.",
            "career-path.md": "Where you want to be, the gap, and the next moves.",
        },
    },
    {
        "id": "08", "slug": "brand", "title": "Branding & Authority", "gives": "visibility",
        "governs": "What the world knows about you: positioning, platforms, content, talks, press, and the content engine.",
        "notes": {
            "positioning.md": "How you introduce yourself, what you are known for, and for whom.",
            "content-ideas.md": "Running list of content ideas pulled from journals, meetings and learning.",
            "published.md": "Log of talks, posts, articles and interviews, with links.",
        },
    },
    {
        "id": "09", "slug": "work", "title": "Work & Opportunity", "gives": "opportunity",
        "governs": "Your businesses, projects and roles, the work you need to do, and every opportunity that comes in, assessed with deal cards.",
        "notes": {
            "portfolio.md": "Businesses, roles and projects you are involved in, with your stake and status.",
            "decision-log.md": "Major decisions: options, reasoning, what you chose, and how it turned out.",
        },
        "folders": ["businesses", "projects", "deals"],
    },
    {
        "id": "10", "slug": "finance", "title": "Finance & Wealth", "gives": "resources",
        "governs": "Net worth, cash flow, spending tiers, commitments, investments and financial goals.",
        "notes": {
            "net-worth.md": "Assets and liabilities by category. Totals only; no account numbers.",
            "cash-flow-tiers.md": "Tier 1 basics, tier 2 commitments, tier 3 lifestyle, tier 4 investment. Monthly amounts and income.",
            "investments.md": "Portfolio summary and investment rules (e.g. cash-flow first, equity upside second).",
        },
        "private": ["net-worth.md", "cash-flow-tiers.md", "investments.md"],
    },
    {
        "id": "11", "slug": "lifestyle", "title": "Lifestyle & Fulfilment", "gives": "fulfilment",
        "governs": "What you enjoy and want: travel, hobbies, collections, homes, cars, favourite places, and when each want becomes affordable.",
        "notes": {
            "wants.md": "Lifestyle goals with rough cost and the trajectory needed to afford them.",
            "favourite-places.md": "Restaurants and venues you like, with average spend and who you go with.",
            "travel.md": "Trips taken and planned.",
        },
    },
    {
        "id": "12", "slug": "legacy", "title": "Legacy & Stewardship", "gives": "meaning",
        "governs": "What outlives you: giving, ministry, foundations, succession, and what you pass on to family and the people you lead.",
        "notes": {
            "giving.md": "Causes, ministries and people you support, and how.",
            "succession.md": "Who takes over what, and how your knowledge is passed on.",
        },
    },
]

CORE = {
    "profile.md": f"""---
type: profile
alias: ""            # name or pseudonym the clone uses for you
timezone: Asia/Singapore
languages: [English]
onboarding: not-started   # not-started | in-progress | done
current_season: ""
season_started: ""
metaphysics_opt_in: false
onboarding_mode: ""        # quickstart | drip | deep
dashboard: wheel           # wheel | command | today | constellation | journey | vision | scorecard | quest | garden | broadsheet
last_sweep: ""
setup:
  status: not-started      # not-started | in-progress | done
  vault: done
  basics: ""
  telegram: ""             # done | skipped
  google: ""               # done | skipped
  checkins: ""
created: {TODAY}
---

# Profile

The basics your Mono Sapiens needs. Keep it short. Personal history goes in `root.md`.
""",
    "north-star.md": f"""---
type: north-star
updated: {TODAY}
---

# North star

Lifelong goals, written as declarations: present tense, as if already true.
"I am extremely healthy", not "I will get healthy". Group them by pillar.

## Faith & inner compass

## Identity & life vision

## Health & longevity

## Time & energy

## People & relationships

## Learning & development

## Career & profession

## Branding & authority

## Work & opportunity

## Finance & wealth

## Lifestyle & fulfilment

## Legacy & stewardship
""",
    "root.md": f"""---
type: root
sensitivity: private
updated: {TODAY}
---

# Root: life story

Where you come from and why you think the way you do. Childhood, family, school,
service, first jobs, first business, partners, turning points, lessons.
Filled in during onboarding (the "roots" round) and added to over time.
""",
    "current-season.md": f"""---
type: season
season: ""
started: ""
review_by: ""
updated: {TODAY}
---

# Current season

What life is like right now, pillar by pillar, and the 3 to 5 things that matter most this season.

## Focus this season

## Pillar snapshot

| Pillar | Score (1-10) | One line |
|---|---|---|
""",
}


def pillar_readme(p: dict) -> str:
    notes = "\n".join(f"- `{name}`: {desc}" for name, desc in p.get("notes", {}).items())
    folders = "\n".join(f"- `{f}/`" for f in p.get("folders", []))
    parts = [
        "---",
        "type: pillar",
        f"pillar: \"{p['id']}\"",
        f"title: \"{p['title']}\"",
        f"gives: {p['gives']}",
        "score:              # your own 1-10 rating, set at each season audit",
        "onboarding_answered: 0",
        "onboarding_total: 10",
        f"updated: {TODAY}",
        "---",
        "",
        f"# {p['id']} · {p['title']}",
        "",
        f"**Gives:** {p['gives']}",
        "",
        f"**Governs:** {p['governs']}",
        "",
        "## What lives here",
        "",
        notes,
    ]
    if folders:
        parts += ["", "## Folders", "", folders]
    parts += ["", "## Onboarding answers", "", "Saved in `onboarding.md` in this folder.", ""]
    return "\n".join(parts)


def note_body(title: str, desc: str, private: bool) -> str:
    sens = "\nsensitivity: private" if private else ""
    return f"---\ntype: note\nupdated: {TODAY}{sens}\n---\n\n# {title}\n\n{desc}\n"


def write_if_missing(path: Path, text: str, created: list[str]) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    created.append(str(path))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=os.environ.get("MONOSAPIENS_VAULT", "~/monosapiens"))
    vault = Path(ap.parse_args().vault).expanduser()
    created: list[str] = []

    write_if_missing(vault / "vault.yaml", (
        f"vault_version: \"{VAULT_VERSION}\"\n"
        f"created: {TODAY}\n"
        f"last_migrated: {TODAY}\n"
        "pillars: 12\n"
    ), created)

    for name, text in CORE.items():
        write_if_missing(vault / "00-core" / name, text, created)

    for p in PILLARS:
        folder = vault / f"{p['id']}-{p['slug']}"
        write_if_missing(folder / "README.md", pillar_readme(p), created)
        write_if_missing(folder / "onboarding.md",
                         f"---\ntype: onboarding\npillar: \"{p['id']}\"\nupdated: {TODAY}\n---\n\n# Onboarding · {p['title']}\n\nQuestions and answers from onboarding. Newest round at the bottom.\n",
                         created)
        for name, desc in p.get("notes", {}).items():
            title = name.removesuffix(".md").replace("-", " ").capitalize()
            write_if_missing(folder / name, note_body(title, desc, name in p.get("private", [])), created)
        for sub in p.get("folders", []):
            (folder / sub).mkdir(parents=True, exist_ok=True)

    write_if_missing(vault / "04-time" / "168-budget.md", f"""---
type: time-budget
updated: {TODAY}
# Planned hours per week. Must add up to 168. Edit freely.
hours:
  sleep: 49
  health-and-grooming: 8
  faith: 6
  spouse-or-partner: 8
  family: 8
  social: 6
  commute: 10
  admin: 10
  personal-development: 10
  work: 53
---

# 168-hour budget

Fixed things first (sleep, health, faith, family), then commute, admin and growth, then work.
Work hours can be split further in the notes below (deals, business development, systems, people, ideation).
""", created)

    write_if_missing(vault / "04-time" / "tags.md", f"""---
type: time-tags
updated: {TODAY}
categories: [sleep, health-and-grooming, faith, spouse-or-partner, family, social, commute, admin, personal-development, work, unaccounted]
businesses: []         # e.g. [excel-partners, work-joint, befine]
---

# Calendar tagging rules

One rule per line. Your clone adds a rule every time it has to ask you, so it never asks twice.

- Church, care group, prayer → faith
- Gym, doctor, haircut, massage → health-and-grooming
- Dinner with spouse → spouse-or-partner
""", created)
    (vault / "04-time" / "weeks").mkdir(parents=True, exist_ok=True)

    write_if_missing(vault / "05-people" / "people" / "_template.md", """---
type: person
name: ""
relationship: ""       # family | friend | partner | client | mentor | team
circle: monthly        # weekly | monthly | quarterly | yearly | archive
birthday: ""           # MM-DD or YYYY-MM-DD
last_met: ""
next_touch: ""
annual_budget: 0       # money you plan to invest in this relationship per year
spent_this_year: 0
email: ""
last_contact: ""       # last email/message (not a meeting)
tags: []
---

# Name

## FORM
- **Family:**
- **Occupation:**
- **Recreation:**
- **Money / means:**
- **Health:**
- **Dreams & desires:**

## Notes from meetings
Newest at the top. Date, what you talked about, follow-ups.
""", created)

    write_if_missing(vault / "09-work" / "deals" / "_template.md", """---
type: deal
title: ""
status: open           # open | won | passed | parked
received: ""
decide_by: ""
---

# Deal card

- **Opportunity & context:**
- **Budget:** (money in, money needed, compensation)
- **Authority:** (who decides)
- **Need:** (what they need, what you need)
- **Timeline:**

## Assessment
Fit with north star, cash-flow first vs equity upside, risk, who to do it with.

## Decision
""", created)

    for d in ["journal", "inbox", "dashboard", ".system/backups", ".system/migrations"]:
        (vault / d).mkdir(parents=True, exist_ok=True)

    # Code (not data): always refresh the vault's copy of the tools from the shipped skill.
    here = Path(__file__).resolve().parent
    import shutil
    for tool in ("build_dashboard.py", "init_vault.py"):
        src, dst = here / tool, vault / ".system" / tool
        if src.exists() and src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
    tsrc = here.parent / "dashboards"
    tdst = vault / ".system" / "dashboards"
    if tsrc.is_dir() and tsrc.resolve() != tdst.resolve():
        tdst.mkdir(parents=True, exist_ok=True)
        for f in tsrc.glob("*.html"):
            shutil.copy2(f, tdst / f.name)

    write_if_missing(vault / "Home.md", """# Mono Sapiens

Start here. This vault is your digital clone's memory.

- Core: [[00-core/profile]] · [[00-core/north-star]] · [[00-core/root]] · [[00-core/current-season]]
- Pillars: [[01-faith/README|Faith]] · [[02-identity/README|Identity]] · [[03-health/README|Health]] · [[04-time/README|Time]] · [[05-people/README|People]] · [[06-learning/README|Learning]] · [[07-career/README|Career]] · [[08-brand/README|Brand]] · [[09-work/README|Work]] · [[10-finance/README|Finance]] · [[11-lifestyle/README|Lifestyle]] · [[12-legacy/README|Legacy]]
- Daily: `journal/` · Unsorted: `inbox/`
- Dashboard: `dashboard/index.html` (rebuilt by your clone after every change)
""", created)

    print(f"Vault: {vault}")
    print(f"Created {len(created)} file(s).")


if __name__ == "__main__":
    main()
