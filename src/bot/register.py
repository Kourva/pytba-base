from __future__ import annotations

from telebot.async_telebot import AsyncTeleBot

from bot.handlers import (
    example_command,
    help_command,
    language_command,
    start_command,
)
from logger import logger


def register(bot: AsyncTeleBot) -> None:
    """Registers one handler module per feature. Add new features here."""
    start_command(bot)
    help_command(bot)
    language_command(bot)
    example_command(bot)
    logger.info("Handlers and callbacks registered")
