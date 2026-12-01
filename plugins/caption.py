import asyncio
import datetime
import logging

from pyrogram import filters
from pyrogram.errors import FloodWait
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot import AutoCaptionBot
from database.database import (
    del_button, del_caption, get_button, get_caption, update_button, update_caption,
)

logger = logging.getLogger(__name__)


def _channel_key(value):
    value = str(value).strip()
    if value.startswith("-100"):
        value = value[4:]
    return int(value)


def _parse_button(value):
    name, separator, url = value.partition(" | ")
    if not separator or not name.strip() or not url.strip():
        raise ValueError("Use: Button name | https://example.com")
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(name.strip(), url=url.strip())]]
    )


@AutoCaptionBot.on_message(filters.private & filters.text & ~filters.edited)
async def set_or_remove(bot, message):
    parts = message.text.strip().split(maxsplit=2)
    command = parts[0].split("@", 1)[0].lower()
    args = parts[1:]

    if command in ("/set_cap", "/set_btn"):
        if len(args) != 2:
            example = (
                "/set_cap -1001234567890 Your caption"
                if command == "/set_cap"
                else "/set_btn -1001234567890 Button name | https://t.me/channel"
            )
            return await message.reply_text(f"Usage: `{example}`", quote=True)

        try:
            channel_id = _channel_key(args[0])
        except ValueError:
            return await message.reply_text("Invalid channel ID.", quote=True)

        value = args[1]
        is_caption = command == "/set_cap"
        getter = get_caption if is_caption else get_button
        setter = update_caption if is_caption else update_button
        label = "Caption" if is_caption else "Button"

        markup = None
        if not is_caption:
            try:
                markup = _parse_button(value)
            except ValueError as error:
                return await message.reply_text(str(error), quote=True)

        # get_caption/get_button return None when no record exists; they do not raise.
        if await getter(channel_id) is not None:
            suffix = "cap" if is_caption else "btn"
            return await message.reply_text(
                f"A {label.lower()} is already set. Remove it with /rmv_{suffix} first.",
                quote=True,
            )

        await setter(channel_id, value)
        return await message.reply_text(
            f"**--Your {label}--:**\n\n{value}",
            quote=True,
            reply_markup=markup,
        )

    if command in ("/rmv_cap", "/rmv_btn"):
        if len(args) != 1:
            return await message.reply_text(
                f"Usage: `{command} -1001234567890`", quote=True
            )
        try:
            channel_id = _channel_key(args[0])
        except ValueError:
            return await message.reply_text("Invalid channel ID.", quote=True)

        is_caption = command == "/rmv_cap"
        getter = get_caption if is_caption else get_button
        remover = del_caption if is_caption else del_button
        label = "Caption" if is_caption else "Button"
        if await getter(channel_id) is None:
            return await message.reply_text(f"{label} is not set yet.", quote=True)
        await remover(channel_id)
        return await message.reply_text(f"✅ {label} removed successfully.", quote=True)


def _make_caption(template, media):
    filename = getattr(media, "file_name", None) or ""
    extension = "." + filename.rsplit(".", 1)[1] if "." in filename else ""
    duration = getattr(media, "duration", None)
    replacements = {
        "{filename}": filename,
        "{ext}": extension,
        "{mime_type}": getattr(media, "mime_type", None) or "",
        "{duration}": str(datetime.timedelta(seconds=duration or 0)),
        "{width}": str(getattr(media, "width", None) or ""),
        "{height}": str(getattr(media, "height", None) or ""),
        "{artist}": getattr(media, "performer", None) or "",
        "{title}": getattr(media, "title", None) or "",
    }
    for placeholder, value in replacements.items():
        template = template.replace(placeholder, value)
    return template


async def _edit_message(bot, message, caption, markup):
    while True:
        try:
            await bot.edit_message_caption(
                chat_id=message.chat.id,
                message_id=message.id,
                caption=caption,
                parse_mode="markdown" if caption is not None else None,
                reply_markup=markup,
            )
            return
        except FloodWait as error:
            wait_seconds = getattr(error, "value", getattr(error, "x", 1))
            logger.warning("Flood wait: sleeping for %s seconds", wait_seconds)
            await asyncio.sleep(wait_seconds)
        except Exception:
            logger.exception(
                "Failed to apply caption/button to message %s in channel %s",
                message.id,
                message.chat.id,
            )
            return


@AutoCaptionBot.on_message(
    filters.channel & (filters.video | filters.document | filters.audio)
    & ~filters.edited,
    group=-1,
)
async def apply_caption_and_button(bot, message):
    media = message.video or message.document or message.audio
    channel_id = _channel_key(message.chat.id)

    caption_record = await get_caption(channel_id)
    button_record = await get_button(channel_id)

    caption = (
        _make_caption(caption_record.caption, media)
        if caption_record is not None
        else None
    )

    markup = None
    if button_record is not None:
        try:
            markup = _parse_button(button_record.button)
        except ValueError:
            logger.error("Invalid saved button for channel %s", channel_id)

    if caption is not None or markup is not None:
        await _edit_message(bot, message, caption, markup)
