# Copy this file to add a new feature handler.
# 1. Write a function that takes the bot and registers its handlers.
# 2. Export the function in handlers/__init__.py.
# 3. Call the function in register.py.
# This example shows a command, callback data and the database through Model classes.
from __future__ import annotations

from telebot.async_telebot import AsyncTeleBot
from telebot.types import CallbackQuery, Message
from telebot.util import extract_arguments

from bot.menus import example_menu
from bot.utils.storage import get_user, translate
from database import KeyValue
from telegram import safe_edit, typing, unpack


def example_command(bot: AsyncTeleBot) -> None:
    @bot.message_handler(commands=["ping"])
    async def _(message: Message) -> None:
        user = await get_user(message.from_user)
        t = translate(user)
        async with typing(bot, message.chat.id):
            count = await KeyValue.bump(f"pings:{user.id}")
        await bot.reply_to(message, t("example.ping", count=count), reply_markup=example_menu(t))

    @bot.message_handler(commands=["echo"])
    async def _(message: Message) -> None:
        user = await get_user(message.from_user)
        t = translate(user)
        text = extract_arguments(message.text).strip()
        if not text:
            await bot.reply_to(message, t("example.echo_usage"))
            return
        await bot.reply_to(message, t("example.echo", text=text))

    @bot.callback_query_handler(func=lambda call: call.data.startswith("ex:"))
    async def _(call: CallbackQuery) -> None:
        if call.message is None:
            await bot.answer_callback_query(call.id)
            return

        user = await get_user(call.from_user)
        t = translate(user)
        _, action = unpack(call.data)

        if action == "ping":
            count = await KeyValue.bump(f"pings:{user.id}")
            await bot.answer_callback_query(call.id)
            await safe_edit(
                bot,
                call.message.chat.id,
                call.message.message_id,
                t("example.ping", count=count),
                reply_markup=example_menu(t),
            )
        else:
            await bot.answer_callback_query(call.id, t("common.unknown"), show_alert=True)
