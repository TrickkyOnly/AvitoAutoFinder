from __future__ import annotations

import html
import logging
from typing import Any

import requests

from avito_parser import AvitoItem


logger = logging.getLogger(__name__)


def escape_html(value: str | None) -> str:
    return html.escape(value or "Не указано")


def build_message(item: AvitoItem) -> str:
    lines = [
        "<b>Новое объявление</b>",
        f"<b>Заголовок:</b> {escape_html(item.title)}",
        f"<b>Цена:</b> {escape_html(item.price)}",
        f"<b>Локация:</b> {escape_html(item.location)}",
        f"<b>Опубликовано:</b> {escape_html(item.published_at)}",
        f'<b>Ссылка:</b> <a href="{escape_html(item.url)}">Открыть объявление</a>',
    ]
    return "\n".join(lines)


def send_telegram_message(token: str, chat_id: str, item: AvitoItem, timeout: int = 20) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": build_message(item),
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    response = requests.post(url, json=payload, timeout=timeout)
    try:
        data: dict[str, Any] = response.json()
    except ValueError:
        response.raise_for_status()
        raise RuntimeError("Telegram API returned a non-JSON response")
    if not response.ok or not data.get("ok", False):
        description = data.get("description", response.text)
        raise RuntimeError(f"Telegram API error: {description}")
    logger.info("Sent item to Telegram: %s", item.item_id)
