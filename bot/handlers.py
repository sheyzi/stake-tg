"""Handlers for the single-step Weekly Bonus flow."""

from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, FSInputFile, Message

from bot import keyboards, texts
from bot.keyboards import CB_CLAIM, CB_LINKED, CB_STATUS, CLAIM_TEXT
from bot.settings import Settings
from bot.storage import Storage

logger = logging.getLogger(__name__)

router = Router(name="bonus")


# --------------------------------------------------------------------------- #
# Sending helpers
# --------------------------------------------------------------------------- #

async def _send_bonus(message: Message, settings: Settings) -> None:
    caption = texts.weekly_bonus_caption(settings.stake_url)
    markup = keyboards.claim_keyboard(settings.stake_url)
    if settings.banner_path.exists():
        await message.answer_photo(
            FSInputFile(settings.banner_path),
            caption=caption,
            reply_markup=markup,
        )
    else:
        logger.warning(
            "Banner not found at %s, sending text instead", settings.banner_path
        )
        await message.answer(caption, reply_markup=markup)


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #

@router.message(CommandStart())
async def cmd_start(message: Message, settings: Settings) -> None:
    await _send_bonus(message, settings)


@router.message(Command("id"))
async def cmd_id(message: Message) -> None:
    await message.answer(texts.YOUR_ID.format(user_id=message.from_user.id))


@router.message(Command("reset"))
async def cmd_reset(message: Message, settings: Settings, store: Storage) -> None:
    user_id = message.from_user.id
    if settings.admin_reset_only and user_id not in settings.admin_ids:
        await message.answer(texts.NOT_AUTHORIZED)
        return
    removed = store.reset(user_id)
    logger.info("Reset requested by %s (removed=%s)", user_id, removed)
    await message.answer(texts.RESET_DONE if removed else texts.RESET_NOTHING)


# --------------------------------------------------------------------------- #
# Legacy button compatibility (in case users tap buttons from older messages)
# --------------------------------------------------------------------------- #

@router.callback_query(F.data.in_({CB_CLAIM, CB_STATUS, CB_LINKED}))
async def on_legacy_callback(callback: CallbackQuery, settings: Settings) -> None:
    await callback.answer()
    if callback.message is not None:
        await _send_bonus(callback.message, settings)


@router.message(F.text == CLAIM_TEXT)
async def on_claim_text(message: Message, settings: Settings) -> None:
    await _send_bonus(message, settings)


# --------------------------------------------------------------------------- #
# Fallback (private chats only, keeps group noise out)
# --------------------------------------------------------------------------- #

@router.message(F.text, F.chat.type == "private")
async def on_any_text(message: Message, settings: Settings) -> None:
    await message.answer(
        texts.FALLBACK,
        reply_markup=keyboards.claim_keyboard(settings.stake_url),
    )
