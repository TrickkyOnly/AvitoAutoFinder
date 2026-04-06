from __future__ import annotations

import logging
import time
from typing import Iterable

import requests

from avito_parser import AvitoItem, fetch_search_page, parse_items
from config import Settings, load_settings
from storage import Storage
from telegram_sender import send_telegram_message


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("avito_monitor")


def main() -> None:
    settings = load_settings()
    storage = Storage(settings.database_path)
    logger.info("Starting Avito monitor")
    logger.info("Search URL: %s", settings.avito_search_url)

    while True:
        process_cycle(settings, storage)
        time.sleep(settings.check_interval_seconds)


def process_cycle(settings: Settings, storage: Storage) -> None:
    try:
        html = fetch_search_page(
            settings.avito_search_url,
            user_agent=settings.user_agent,
        )
        items = parse_items(html, settings.avito_search_url)
    except requests.Timeout:
        logger.error("Timeout while fetching Avito page")
        return
    except requests.RequestException as exc:
        logger.error("Network error while fetching Avito page: %s", exc)
        return
    except Exception as exc:
        logger.error("Unexpected error while parsing Avito page: %s", exc)
        return

    if not items:
        logger.info("No items found on this cycle")
        return

    new_items = get_new_items(items[: settings.max_items_per_check], storage)
    if not new_items:
        logger.info("No new items found")
        return

    for item in new_items:
        try:
            send_telegram_message(
                settings.telegram_bot_token,
                settings.telegram_chat_id,
                item,
            )
            storage.mark_sent(item.item_id, item.title, item.url)
        except requests.RequestException as exc:
            logger.error("Telegram network error for %s: %s", item.item_id, exc)
        except Exception as exc:
            logger.error("Failed to send item %s: %s", item.item_id, exc)


def get_new_items(items: Iterable[AvitoItem], storage: Storage) -> list[AvitoItem]:
    new_items: list[AvitoItem] = []
    for item in items:
        try:
            if storage.has_item(item.item_id):
                continue
            new_items.append(item)
        except Exception as exc:
            logger.error("Storage check failed for %s: %s", item.item_id, exc)
            continue
    return new_items


if __name__ == "__main__":
    main()
