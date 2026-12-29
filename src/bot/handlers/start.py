from __future__ import annotations

from telebot.async_telebot import AsyncTeleBot
from telebot.types import CallbackQuery, Message

from bot.handlers.help import help_text
from bot.menus import back_menu, example_menu, language_menu, main_menu, welcome_text
from bot.utils.checks import is_sudo
from bot.utils.storage import get_user, translate
from database import User
from telegram import safe_edit, unpack


def start_command(bot: AsyncTeleBot) -> None:
    @bot.message_handler(commands=["start", "restart"])
    async def _(message: Message) -> None:
        existing = await User.get(id=message.from_user.id)
        user = await get_user(message.from_user)
        t = translate(user)

        name = user.display_name
        if is_sudo(user.id):
            name = f"{name} ({t('start.admin')})"

        await bot.send_chat_action(chat_id=message.chat.id, action="typing")
        await bot.reply_to(
            message,
            welcome_text(t, name, existing is not None),
            reply_markup=main_menu(t),
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith("menu:"))
    async def _(call: CallbackQuery) -> None:
        if call.message is None:
            await bot.answer_callback_query(call.id)
            return

        user = await get_user(call.from_user)
        t = translate(user)
        action = unpack(call.data)[1]
        chat_id = call.message.chat.id
        message_id = call.message.message_id

        if action == "back":
            await bot.answer_callback_query(call.id)
            await safe_edit(
                bot,
                chat_id,
                message_id,
                welcome_text(t, user.display_name, True),
                reply_markup=main_menu(t),
            )
        elif action == "language":
            await bot.answer_callback_query(call.id)
            await safe_edit(bot, chat_id, message_id, t("language.title"), reply_markup=language_menu(t))
        elif action == "help":
            await bot.answer_callback_query(call.id)
            await safe_edit(
                bot,
                chat_id,
                message_id,
                help_text(t),
                parse_mode="MarkdownV2",
                reply_markup=back_menu(t),
            )
        elif action == "example":
            await bot.answer_callback_query(call.id)
            await safe_edit(bot, chat_id, message_id, t("example.menu"), reply_markup=example_menu(t))
        else:
            await bot.answer_callback_query(call.id, t("common.unknown"), show_alert=True)
