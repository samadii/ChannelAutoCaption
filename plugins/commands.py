from pyrogram import filters
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from bot import AutoCaptionBot
from translation import Translation


START_BUTTON = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton("About Markdown", callback_data="markdown_data"),
            InlineKeyboardButton("About Dynamic", callback_data="dynamic_data"),
        ],
        [
            InlineKeyboardButton("Source Code", url="https://github.com/Soebb/ChannelAutoCaption"),
            InlineKeyboardButton("🔐 CLOSE", callback_data="close_data"),
        ],
    ]
)


@AutoCaptionBot.on_message(filters.command("start") & filters.private)
async def start(bot, message):
    await message.reply_text(
        Translation.START_TEXT.format(message.from_user.first_name),
        parse_mode="markdown",
        disable_web_page_preview=True,
        reply_markup=START_BUTTON,
    )


@AutoCaptionBot.on_callback_query()
async def callbacks(bot, query: CallbackQuery):
    if query.data == "close_data":
        await query.message.delete()
        await query.answer()
        return

    if query.data == "back_data":
        text = Translation.START_TEXT.format(query.from_user.first_name)
        parse_mode = "markdown"
        markup = START_BUTTON
    elif query.data == "markdown_data":
        text = Translation.MARKDOWN_TEXT
        parse_mode = "html"
        markup = None
    elif query.data == "dynamic_data":
        text = Translation.DYNAMIC_TEXT
        parse_mode = "html"
        markup = None
    else:
        await query.answer()
        return

    if markup is None:
        markup = InlineKeyboardMarkup(
            [[
                InlineKeyboardButton("⬇️ BACK", callback_data="back_data"),
                InlineKeyboardButton("🔐 CLOSE", callback_data="close_data"),
            ]]
        )

    await query.message.edit_text(
        text,
        parse_mode=parse_mode,
        disable_web_page_preview=True,
        reply_markup=markup,
    )
    await query.answer()
