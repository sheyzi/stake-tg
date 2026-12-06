"""All user-facing copy in one place, HTML parse mode."""

from __future__ import annotations

import html


def weekly_bonus_caption(stake_url: str) -> str:
    safe_url = html.escape(stake_url, quote=True)
    return (
        "<b>Weekly Bonus</b>\n\n"
        "💸 VIP Weekly Crypto Bonus\n"
        "💰 Total VIP Weekly Bonus: $21,303,804!\n\n"
        "Please note that the weekly boost includes all activity from midnight "
        "and is only available to people who have played in the last 1 week\n\n"
        "Please make sure you claim your weekly bonus through the dedicated URL "
        "you’re currently playing on.\n\n"
        f'<a href="{safe_url}">Click here to claim bonus on Stake</a>'
    )


RESET_DONE = "♻️ Demo state reset. Send /start to view the bonus message again."

RESET_NOTHING = "Nothing to reset — you haven't started yet."

NOT_AUTHORIZED = "⛔ You're not allowed to use that command."

YOUR_ID = (
    "Your Telegram user ID is <code>{user_id}</code>.\n"
    "Add it to <code>ADMIN_IDS</code> in .env to unlock /reset."
)

FALLBACK = "Tap the <b>Claim Bonus</b> button below to claim your bonus on Stake."
