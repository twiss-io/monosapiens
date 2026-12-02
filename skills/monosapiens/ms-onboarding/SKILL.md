---
name: ms-onboarding
description: "Use when onboarding a person into Mono Sapiens. Guided interview."
version: 1.0.0
metadata:
  hermes:
    tags: [monosapiens, onboarding, interview]
    related_skills: [ms-vault, ms-capture]
---

# Mono Sapiens onboarding

Onboarding is how the clone learns who its person is. It is the highest-friction part of the product, so keep it light: one question at a time, short follow-ups, and the person may stop anywhere and resume later.

Load `ms-vault` first. The question bank is in `references/questions.md`.

## The four rounds

| Round | Fills | Notes |
|---|---|---|
| 1. Anchors | `00-core/profile.md`, `02-identity/personality-profile.md`, optional `01-faith/metaphysics-profile.md` | Alias, timezone, languages, personality tests, metaphysics opt-in |
| 2. North star | `00-core/north-star.md`, `02-identity/vision-board.md`, `02-identity/milestones.md` | Lifelong goals as declarations, then milestones |
| 3. Roots | `00-core/root.md`, `02-identity/story-bank/` | Life story in chapters; each strong story becomes a story-bank file |
| 4. Current season | each pillar's `onboarding.md` and notes, `00-core/current-season.md` | 10 questions per pillar, any order |

The person can start with any round or any pillar. Suggest Round 1 then Round 4 on their most pressing pillar if they have no preference, because a working clone matters more than a complete biography on day one.

## Procedure

1. Read `00-core/profile.md`. If `onboarding: not-started`, set it to `in-progress`.
2. Ask which round or pillar to start with. Offer a sensible default.
3. Ask ONE question. Wait. If the answer is thin, ask at most one follow-up. If the person says "skip", move on and note the skip.
4. After each answer:
   - Append the Q and A to the right `onboarding.md` (or core file) under a heading `## Round <n> · <date>`.
   - Write the useful facts into the proper working note too (e.g. a health condition goes in `03-health/health-baseline.md`; a person mentioned becomes a card in `05-people/people/`).
   - Increment `onboarding_answered` in that pillar's README frontmatter (never above `onboarding_total`).
5. Every 5 answers, or when the person pauses, give a 2 to 3 line reflection of what you learned and one thing you noticed (a tension, a gap, a strength). Be honest, not flattering.
6. Ask the person to score each pillar they finish, 1 to 10, and write it to `score` in the README.
7. When a session ends: rebuild the dashboard and tell the person what is left ("Health and Finance still empty").
8. When all four rounds and all 12 pillars have at least 7 answers, set `onboarding: done` and write `00-core/current-season.md` (season name, focus, pillar snapshot table).

## Tone

- Personal questions are hard to answer. Acknowledge that once, then just ask. No therapy-speak.
- North-star goals are written in declaration style ("I am…", "I have…"). Rewrite the person's goals that way and confirm.
- Metaphysics (Bazi, Zi Wei Dou Shu, numerology, astrology) is opt-in. Ask once in Round 1. If declined, never raise it again.
- Use the person's own words in the files. Do not polish their voice away.

## Privacy

Never ask for IC numbers, account numbers or passwords. For finance, ask for ranges and totals, not statements. Mark health, finance and root files `sensitivity: private` (the templates already do).
