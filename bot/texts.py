"""All user-facing copy in one place, HTML parse mode."""

from __future__ import annotations

import html


def weekly_bonus_caption(stake_url: str) -> str:
    safe_url = html.escape(stake_url, quote=True)
    return (
        "<b>🚨 December Post Monthly Bonus 🚨</b>\n\n"
        "The December Post Monthly bonus is here! Emails have been sent to all "
        "eligible Stake players &amp; VIP's.\n\n"
        f'<a href="{safe_url}">Claim here!</a>'
    )


RESET_DONE = "♻️ Demo state reset. Send /start to view the bonus message again."

RESET_NOTHING = "Nothing to reset — you haven't started yet."

NOT_AUTHORIZED = "⛔ You're not allowed to use that command."

YOUR_ID = (
    "Your Telegram user ID is <code>{user_id}</code>.\n"
    "Add it to <code>ADMIN_IDS</code> in .env to unlock /reset."
)

FALLBACK = "Send /start to see the latest bonus."
