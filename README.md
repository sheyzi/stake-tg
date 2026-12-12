# VIP Rewards — Telegram demo bot

A three-step demo flow modelled on the "Stake VIP Rewards" bot:

```
/start  ->  Claim Bonus  ->  Link your account (redirect to Stake)
```

After claiming, returning users get a status card: if they haven't linked yet
they can jump back to Stake; if they have, they can mark it and the bot shows a
"processing" state.

Built with **aiogram 3**, **long polling**, and a small **SQLite** store. Deploys
to any always-on Docker host — including **Coolify**.

---

## 1. Get a bot token from @BotFather

1. Open Telegram and search for **@BotFather** (verified badge).
2. Send `/newbot`.
3. Choose a display name, then a username ending in `bot`
   (e.g. `viprewards_demo_bot`).
4. BotFather replies with a token like `8123456789:AAH...`.
5. Optional polish: `/setuserpic` for the avatar, `/setcommands` to add
   `/start`, `/id`, and `/reset` to the menu.
6. Keep the token secret. If it leaks, send `/revoke` to BotFather and update
   your environment.

## 2. Configure

```bash
cp .env.example .env
# edit .env and paste BOT_TOKEN
```

| Variable     | Required | Default             | Purpose                                  |
| ------------ | -------- | ------------------- | ---------------------------------------- |
| `BOT_TOKEN`  | yes      | —                   | Token from @BotFather                    |
| `STAKE_URL`  | no       | `https://stake.com` | Where "Link Account" redirects            |
| `ADMIN_IDS`  | no       | empty               | Comma-separated IDs allowed to run `/reset` |
| `DB_PATH`    | no       | `data/bot.db`       | SQLite file location                     |
| `PROCESSING_DELAY` | no | `2.5`             | Seconds the temporary "processing" message stays; `0` turns it off |

> Leave `ADMIN_IDS` empty for a demo: then anyone can `/reset` their own state.
> Set it for anything public.

## 3. Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

Message your bot `/start`. `/reset` clears your claim so you can rehearse again.

## 4. Deploy with Docker / Coolify

The bot is an outbound-only worker: no ports, no domain, no webhook.

**Docker:**

```bash
docker build -t stake-tg-bot .
docker run -d --name stake-tg-bot --restart unless-stopped \
  --env-file .env -v "$PWD/data:/app/data" stake-tg-bot
```

**Coolify:**

1. **New Resource → Application → Git repository** pointing at this repo.
2. Build pack: **Dockerfile**.
3. Add environment variables: `BOT_TOKEN`, `STAKE_URL`, optionally `ADMIN_IDS`.
   (Don't upload `.env`.)
4. Add a **persistent volume** mounted at `/app/data` so claims survive
   redeploys. `DB_PATH` is already set to `/app/data/bot.db` in the image.
5. Deploy. No domain or exposed port is needed. If your Coolify version insists
   on an FQDN for applications, publish a placeholder domain and simply leave
   the container port unexposed — polling works regardless.
6. Enable auto-deploy on push if you want.

Restart policy is `unless-stopped`, so the bot comes back after crashes and
host reboots.

## 5. How it works

- `/start` sends `assets/banner.jpg` with the bonus caption and an inline
  "Claim here!" text link — there is no button.
- First claim inserts a row in SQLite (`awaiting_link`), briefly shows a
  temporary "⏳ Processing your bonus…" message, deletes it after
  `PROCESSING_DELAY`, then sends the redirect card with a URL button to
  `STAKE_URL`.
- "I've Linked My Account" shows a temporary "⏳ Verifying your account…"
  message the same way, then switches the card to `processing`.
- Tapping Claim Bonus again on an already-claimed account shows:
  - `🔗 Complete Linking` → back to Stake
  - `✅ I've Linked My Account` → status becomes `processing`
- There is no real signal from Stake that linking finished, so "I've linked" is
  the user's confirmation. Wire a real postback later if you ever have one.
- `/reset` (admin-gated when `ADMIN_IDS` is set) clears the caller's row.
- `/id` replies with the caller's numeric Telegram ID — handy for `ADMIN_IDS`.

## 6. Assets

`assets/banner.jpg`, `assets/gift.png`, and `assets/avatar.png` are generated
placeholders drawn with ImageMagick. Replace them with real artwork using the
same filenames.

- `banner.jpg` — `/start` card (640×360)
- `gift.png` — link-to-claim card (800×800)
- `avatar.png` — bot profile picture (1024×1024, safe for Telegram's circular crop)
- `promo-960x540.png` / `promo-640x360.png` — 16:9 promo banner for posts,
  pinned messages, and link previews

To set the profile picture: **@BotFather → `/setuserpic` → choose the bot →
upload `assets/avatar.png`**. It can take a few minutes to refresh in chats.
Alternatively, apply it from the CLI:

```bash
python scripts/set_avatar.py
```

Regenerate the images:

```bash
./scripts/build_assets.sh   # banner + gift
./scripts/build_avatar.sh   # profile picture
./scripts/build_promo.sh    # 960x540 + 640x360 promo banner
```

## 7. Troubleshooting

| Symptom | Fix |
| --- | --- |
| `BOT_TOKEN is not set` | `.env` missing, or env vars not set in Coolify |
| `409 Conflict` / `terminated by other getUpdates` | Two instances polling the same token — stop one |
| Bot silent after deploy | Check container logs; confirm `python -m bot.main` is the command |
| Claims reset after redeploy | `/app/data` isn't a persistent volume |
| `Conflict: can't use getUpdates when webhook is active` | The bot clears the webhook on startup; if it persists, call `https://api.telegram.org/bot<TOKEN>/deleteWebhook` manually |

## Note

This is a demo/placeholder experience. It is not affiliated with or endorsed by
Stake. Use your own branding and links before showing it to anyone.
