# Telegram Digest MCP

Локальный сервис для получения сообщений из Telegram каналов через MCP (Model Context Protocol).

## Требования

- Python 3.11+
- Telegram API credentials (API_ID и API_HASH)

## Получение API credentials

1. Перейдите на https://my.telegram.org/apps
2. Авторизуйтесь
3. Создайте приложение и получите `api_id` и `api_hash`

## Установка

```bash
# Клонируйте репозиторий
git clone <repository-url>
cd tg_assistent_mcp

# Установите зависимости (выберите один способ)

# Способ 1: pip
pip install -e .

# Способ 2: uv (рекомендуется)
uv pip install -e .

# Способ 3: poetry
poetry install
```

## Настройка переменных окружения

Создайте файл `.env` или экспортируйте переменные:

```bash
# Windows (PowerShell)
$env:TELEGRAM_API_ID="your_api_id"
$env:TELEGRAM_API_HASH="your_api_hash"

# Linux/macOS
export TELEGRAM_API_ID="your_api_id"
export TELEGRAM_API_HASH="your_api_hash"
```

## Использование

### 1. Вход в Telegram

```bash
tg-digest login
```

Интерактивно введите номер телефона, код подтверждения и 2FA (если настроен).

### 2. Добавить источник (канал/чат)

```bash
# По username
tg-digest add-source @channelname

# По ссылке
tg-digest add-source https://t.me/channelname
```

### 3. Просмотр источников

```bash
tg-digest list-sources
```

### 4. Синхронизация сообщений

```bash
# Синхронизировать за последние 24 часа
tg-digest sync --since-hours 24

# За последние 2 часа
tg-digest sync --since-hours 2
```

### 5. Запуск MCP сервера

```bash
tg-digest serve
```

Сервер запустится в stdio режиме и будет ожидать JSON-RPC запросы.

## MCP Tools

### list_sources

Получить список источников.

**Input:**
```json
{
  "enabled_only": false
}
```

**Output:**
```json
{
  "sources": [
    {
      "id": 1,
      "title": "Channel Name",
      "username": "channelname",
      "enabled": 1
    }
  ]
}
```

### get_unread

Получить непрочитанные сообщения.

**Input:**
```json
{
  "source_ids": [1, 2],
  "limit": 500,
  "since": "2024-01-01T00:00:00"
}
```

**Output:**
```json
{
  "messages": [
    {
      "source_id": 1,
      "source_title": "Channel Name",
      "tg_message_id": 12345,
      "date": "2024-01-10T12:00:00",
      "text": "Message text",
      "permalink": "https://t.me/channelname/12345"
    }
  ]
}
```

### get_context

Получить контекст сообщения (окно вокруг сообщения).

**Input:**
```json
{
  "source_id": 1,
  "tg_message_id": 12345,
  "before": 2,
  "after": 1
}
```

**Output:**
```json
{
  "messages": [
    {
      "source_id": 1,
      "source_title": "Channel Name",
      "tg_message_id": 12343,
      "date": "2024-01-10T11:58:00",
      "text": "Previous message",
      "permalink": "https://t.me/channelname/12343"
    },
    {
      "source_id": 1,
      "source_title": "Channel Name",
      "tg_message_id": 12345,
      "date": "2024-01-10T12:00:00",
      "text": "Target message",
      "permalink": "https://t.me/channelname/12345"
    }
  ]
}
```

### mark_read

Пометить сообщения как прочитанные.

**Input:**
```json
{
  "source_ids": [1],
  "until": "2024-01-10T12:00:00"
}
```

**Output:**
```json
{
  "updated": 42
}
```

## Пример сценария использования

```bash
# 1. Войти в Telegram
tg-digest login

# 2. Добавить источники
tg-digest add-source @techcrunch
tg-digest add-source @reddit

# 3. Проверить список
tg-digest list-sources

# 4. Синхронизировать сообщения за последние 24 часа
tg-digest sync --since-hours 24

# 5. Запустить MCP сервер
tg-digest serve

# 6. В другом терминале/через MCP client:
# - Вызвать get_unread для получения непрочитанных
# - Прочитать нужные
# - Вызвать mark_read для пометки прочитанных
```

## Структура данных

Данные хранятся в `./data/`:
- `telegram.session` - сессия Telegram
- `app.db` - SQLite база с источниками и сообщениями

## Troubleshooting

**Ошибка "TELEGRAM_API_ID и TELEGRAM_API_HASH должны быть заданы"**
- Убедитесь, что переменные окружения установлены правильно

**Ошибка при добавлении источника**
- Проверьте, что username или ссылка корректны
- Убедитесь, что у вас есть доступ к каналу/чату

**Не синхронизируются сообщения**
- Проверьте, что источник добавлен и enabled=1
- Убедитесь, что в канале есть сообщения за указанный период

## Лицензия

MIT
