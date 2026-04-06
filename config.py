from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Final

from dotenv import load_dotenv


DEFAULT_CHECK_INTERVAL_SECONDS: Final[int] = 60
DEFAULT_MAX_ITEMS_PER_CHECK: Final[int] = 20
DEFAULT_USER_AGENT: Final[str] = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


@dataclass(frozen=True, slots=True)
class Settings:
    telegram_bot_token: str
    telegram_chat_id: str
    avito_search_url: str
    check_interval_seconds: int
    max_items_per_check: int
    user_agent: str
    database_path: str = "sent_items.sqlite3"


def _get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None or not value.strip():
        raise ValueError(f"Missing required environment variable: {name}")
    return value.strip()


def _get_int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer") from exc
    if value <= 0:
        raise ValueError(f"Environment variable {name} must be greater than zero")
    return value


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        telegram_bot_token=_get_env("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=_get_env("TELEGRAM_CHAT_ID"),
        avito_search_url=_get_env("AVITO_SEARCH_URL"),
        check_interval_seconds=_get_int_env("CHECK_INTERVAL_SECONDS", DEFAULT_CHECK_INTERVAL_SECONDS),
        max_items_per_check=_get_int_env("MAX_ITEMS_PER_CHECK", DEFAULT_MAX_ITEMS_PER_CHECK),
        user_agent=_get_env("USER_AGENT", DEFAULT_USER_AGENT),
    )
