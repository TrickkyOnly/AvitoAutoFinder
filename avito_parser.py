from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, List
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup, Tag


@dataclass(frozen=True, slots=True)
class AvitoItem:
    item_id: str
    title: str
    price: str
    url: str
    location: str | None = None
    published_at: str | None = None


def fetch_search_page(url: str, user_agent: str, timeout: int = 20) -> str:
    headers = {
        "User-Agent": user_agent,
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def parse_items(html: str, base_url: str) -> List[AvitoItem]:
    soup = BeautifulSoup(html, "html.parser")
    cards = find_item_cards(soup)
    items: List[AvitoItem] = []
    for card in cards:
        try:
            item = parse_card(card, base_url)
            if item:
                items.append(item)
        except Exception:
            continue
    return items


def find_item_cards(soup: BeautifulSoup) -> Iterable[Tag]:
    selectors = [
        '[data-marker="item"]',
        '[data-marker="catalog-serp"] [data-marker^="item"]',
        'div[class*="item-content"]',
        'article',
    ]
    seen: set[int] = set()
    for selector in selectors:
        for card in soup.select(selector):
            marker = id(card)
            if marker not in seen:
                seen.add(marker)
                yield card


def parse_card(card: Tag, base_url: str) -> AvitoItem | None:
    link = extract_link(card, base_url)
    if not link:
        return None
    title = extract_text(card, ['[itemprop="name"]', '[data-marker="item-title"]', 'h3', 'a'])
    price = extract_text(card, ['meta[itemprop="price"]', '[data-marker="item-price"]', '[class*="price"]'])
    location = extract_text_optional(card, ['[data-marker="item-address"]', '[class*="geo"]', '[class*="address"]'])
    published_at = extract_text_optional(card, ['[data-marker="item-date"]', '[class*="date"]', 'time'])
    item_id = extract_item_id(card, link)
    if not item_id:
        item_id = hash_url(link)
    return AvitoItem(
        item_id=item_id,
        title=clean_text(title) or "Не указано",
        price=clean_text(price) or "Не указано",
        url=link,
        location=clean_text(location) if location else None,
        published_at=clean_text(published_at) if published_at else None,
    )


def extract_link(card: Tag, base_url: str) -> str | None:
    link_tag = card.select_one('a[href*="/"]')
    if not link_tag:
        return None
    href = link_tag.get("href")
    if not href:
        return None
    return urljoin(base_url, href)


def extract_item_id(card: Tag, link: str) -> str | None:
    attrs = [
        card.get("data-item-id"),
        card.get("data-id"),
        card.get("data-marker"),
    ]
    for value in attrs:
        if value:
            match = re.search(r"\d{5,}", str(value))
            if match:
                return match.group(0)
    parsed = urlparse(link)
    match = re.search(r"_(\d+)$", parsed.path)
    if match:
        return match.group(1)
    match = re.search(r"/(\d+)(?:\?|$)", parsed.path)
    if match:
        return match.group(1)
    return None


def hash_url(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def extract_text(card: Tag, selectors: list[str]) -> str:
    for selector in selectors:
        node = card.select_one(selector)
        if not node:
            continue
        if node.name == "meta":
            value = node.get("content")
        elif node.name == "time":
            value = node.get("datetime") or node.get_text(" ", strip=True)
        else:
            value = node.get_text(" ", strip=True)
        if value:
            return value
    return ""


def extract_text_optional(card: Tag, selectors: list[str]) -> str | None:
    value = extract_text(card, selectors)
    return value or None


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value).strip()
