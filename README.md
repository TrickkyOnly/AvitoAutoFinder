# Avito to Telegram Monitor

Python 3.11+ проект для мониторинга новых объявлений на Авито и отправки их в Telegram.

## Что умеет

- регулярно проверяет страницу поиска Авито
- извлекает новые объявления
- хранит уже отправленные объявления в SQLite
- отправляет только новые карточки в Telegram
- переживает ошибки сети, таймауты и частично сломанную верстку

## Установка зависимостей

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Как создать Telegram-бота

1. Откройте `@BotFather` в Telegram.
2. Выполните команду `/newbot`.
3. Задайте имя и username бота.
4. Скопируйте токен, который выдаст BotFather.

## Как узнать `chat_id`

Самый простой вариант:

1. Напишите вашему боту любое сообщение.
2. Откройте в браузере:

```text
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
```

3. Найдите в ответе поле `chat.id`.

Для групп и каналов `chat_id` обычно отрицательный.

## Настройка `.env`

Скопируйте `.env.example` в `.env` и заполните значения:

- `TELEGRAM_BOT_TOKEN` - токен бота
- `TELEGRAM_CHAT_ID` - ваш chat id
- `AVITO_SEARCH_URL` - ссылка на поиск Авито
- `CHECK_INTERVAL_SECONDS` - пауза между проверками
- `MAX_ITEMS_PER_CHECK` - сколько первых карточек обрабатывать за цикл
- `USER_AGENT` - строка User-Agent для запросов

Пример:

```env
TELEGRAM_BOT_TOKEN=123456789:ABCDEF
TELEGRAM_CHAT_ID=123456789
AVITO_SEARCH_URL=https://www.avito.ru/moskva?q=iphone
CHECK_INTERVAL_SECONDS=60
MAX_ITEMS_PER_CHECK=20
USER_AGENT=Mozilla/5.0 ...
```

## Запуск

```bash
python main.py
```

Скрипт будет работать в бесконечном цикле: скачать страницу, найти новые объявления, отправить их в Telegram и ждать следующую проверку.

## Архитектура

- `main.py` - основной цикл, оркестрация обработки и отправки
- `config.py` - загрузка настроек из `.env`
- `avito_parser.py` - загрузка HTML и извлечение карточек объявлений
- `storage.py` - SQLite-хранилище отправленных `item_id`
- `telegram_sender.py` - формирование HTML-сообщения и отправка через Bot API

## Примечания

- Если Авито изменит верстку, чаще всего достаточно поправить селекторы в `avito_parser.py`.
- Если у карточки нет явного ID, проект строит стабильный хэш от ссылки.
