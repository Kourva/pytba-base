from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

SEP = ":"
URL_PREFIXES = ("http://", "https://", "tg://")


def pack(*parts: Any) -> str:
    """ Builds callback data, max 64 bytes for Telegram limit."""
    data = SEP.join(str(part) for part in parts)
    if len(data.encode()) > 64:
        raise ValueError("callback data is longer than 64 bytes")
    return data


def unpack(data: str) -> list[str]:
    return data.split(SEP)


def inline(rows: Iterable[Iterable[tuple[str, str] | tuple[str, str, str]]]) -> InlineKeyboardMarkup:
    """ Builds a keyboard. A target that starts with a URL scheme becomes a URL button."""
    markup = InlineKeyboardMarkup()
    for row in rows:
        buttons = []
        for text, target, *style in row:
            style_name = style[0] if style else None
            if target.startswith(URL_PREFIXES):
                buttons.append(InlineKeyboardButton(text=text, url=target, style=style_name))
            else:
                buttons.append(InlineKeyboardButton(text=text, callback_data=target, style=style_name))
        markup.row(*buttons)
    return markup
