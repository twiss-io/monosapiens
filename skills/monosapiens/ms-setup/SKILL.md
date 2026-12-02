---
name: ms-setup
description: "Use right after Mono Sapiens is installed, or to connect Telegram/Google."
version: 1.0.0
metadata:
  hermes:
    tags: [monosapiens, setup, telegram, google]
    related_skills: [ms-vault, ms-onboarding, google-workspace]
---

# Mono Sapiens setup

Run once after install, in this order. Each step can be skipped and done later ("connect Telegram", "connect Google"). Track progress in `00-core/profile.md` frontmatter under `setup:`. Keep it friendly and quick: one step at a time, say what it is for in one line, then do it.

Never ask the person to paste a password, bot token or OAuth secret into chat. Tokens go in through the desktop app's own screens or a terminal command the person runs themselves.

## Step 1 · Vault (required, ~1 min)

1. Run `python3 $HERMES_HOME/skills/monosapiens/ms-vault/scripts/init_vault.py` (resolve `$HERMES_HOME` with `echo $HERMES_HOME` in the terminal; for this profile it is `~/.hermes/profiles/<profile-name>`). It creates `~/monosapiens` or tops it up without touching existing notes.
2. Run `python3 ~/monosapiens/.system/build_dashboard.py`.
3. Set `setup.vault: done`.

## Step 2 · Basics (required, ~1 min)

1. Ask what to call them (a pseudonym is fine) and their main city / timezone. Write `alias` and `timezone` in `00-core/profile.md`.
2. Set the profile's timezone so check-ins fire at local time: `hermes -p <profile> config set timezone <IANA zone>`.
3. Set `setup.basics: done`.

## Step 3 · Telegram (recommended, ~5 min)

Purpose: briefs and journal prompts on the phone, and talking to the clone anywhere.

Easiest path, in the Hermes desktop app:
1. Select this profile, open **Messaging → Telegram**, press **Create with QR**, scan it in Telegram. Hermes creates the bot, detects their Telegram user ID, writes the token and allowlist, and restarts the gateway.
2. In Telegram, send the new bot `/start`, then `/sethome` so scheduled check-ins land in that chat.

Terminal path (if they prefer):
1. They create a bot with @BotFather and copy the token.
2. They run, themselves: `hermes -p <profile> config set TELEGRAM_BOT_TOKEN <token>` (keep it out of the chat).
3. They get their numeric user ID from @userinfobot. You set `hermes -p <profile> config set TELEGRAM_ALLOWED_USERS <id>` so only they can use the bot.
4. `hermes -p <profile> gateway restart`, then `/start` and `/sethome` in Telegram.

Then ask where check-ins should go. For Telegram: `hermes -p <profile> cron edit <job> --deliver telegram` for each chosen job. For the desktop app, keep `bot-chat:<profile>`.
Set `setup.telegram: done` (or `skipped`).

## Step 4 · Google Calendar + Gmail (recommended, ~10 min)

Purpose: the Time pillar reads the real calendar, the People pillar updates "last met" from meetings and email, and the morning brief knows today's schedule.

Load the `google-workspace` skill and follow its First-Time Setup. (If the skill is missing in this profile, run `hermes -p <profile> skills opt-in --sync` to seed the bundled skills, then load it.) Notes:
- Ask for `--services calendar,email` (add `drive` only if they want it). Read-only use is the default; Mono Sapiens drafts and never sends or books without a yes.
- This needs their own Google Cloud OAuth client once. Walk them through it calmly; it is the fiddliest step and fine to postpone.
- Verify with the skill's `--check`.
Set `setup.google: done` (or `skipped`).

## Step 5 · Check-ins (~1 min)

Run `hermes -p <profile> cron list`. Installed jobs arrive paused. Explain each in one line (morning brief 07:30, evening journal + capture sweep + 2 onboarding questions 21:00, weekly 168 Sunday 18:00, monthly people 1st, quarterly audit). Resume only the ones they say yes to: `hermes -p <profile> cron resume <name>`.
Set `setup.checkins: done`.

## Step 6 · Hand off to onboarding

Set `setup.status: done`, rebuild the dashboard, then offer the quick start from `ms-onboarding`: "About 30 minutes now covers the basics and your top two pillars. The rest comes 2 questions a night. Start now?"

## Dashboard (desktop app)

If the person uses the Hermes desktop app and has the Mono Sapiens dashboard plugin, the first time they open its sidebar page they click **Choose vault folder** and pick `~/monosapiens`.
