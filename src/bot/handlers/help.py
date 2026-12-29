from __future__ import annotations

from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message

from bot.utils.storage import get_user, translate
from telegram.markdown import escape


def help_text(t) -> str:
    body = "\n".join(
        [
            t("help.title"),
            "",
            t("help.intro"),
            "",
            "══════════════",
            t("help.start"),
            "",
            t("help.help"),
            "",
            t("help.language"),
            "",
            t("help.example"),
            "══════════════",
            "",
            t("help.footer"),
        ]
    )
    return escape(body)


def help_command(bot: AsyncTeleBot) -> None:
    @bot.message_handler(commands=["help", "usage"])
    async def _(message: Message) -> None:
        user = await get_user(message.from_user)
        t = translate(user)
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")
        await bot.reply_to(message, help_text(t), parse_mode="MarkdownV2", disable_web_page_preview=True)
