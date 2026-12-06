"""Inline keyboards."""

from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

# Legacy constants kept so old messages/reply keyboards still respond cleanly.
CLAIM_TEXT = "💰 Claim Bonus"
CB_CLAIM = "bonus:claim"
CB_STATUS = "bonus:status"
CB_LINKED = "bonus:linked"


def claim_keyboard(stake_url: str) -> InlineKeyboardMarkup:
    """Single-step blue inline button that opens the Stake URL directly."""
    button = InlineKeyboardButton(
        text="💎 Claim Bonus",
        url=stake_url,
        style="primary",
    )
    return InlineKeyboardMarkup(inline_keyboard=[[button]])
