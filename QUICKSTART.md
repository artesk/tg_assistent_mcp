# Быстрый старт

## 1. Установка зависимостей

### Windows (PowerShell)
```powershell
# Установка через pip
pip install -e .

# Или через requirements.txt
pip install -r requirements.txt
```

### Linux/macOS
```bash
pip install -e .
```

## 2. Настройка переменных окружения

### Windows (PowerShell) - временно для текущей сессии
```powershell
$env:TELEGRAM_API_ID="12345678"
$env:TELEGRAM_API_HASH="abcdef1234567890abcdef1234567890"
```

### Windows (PowerShell) - постоянно для пользователя
```powershell
[System.Environment]::SetEnvironmentVariable('TELEGRAM_API_ID', '12345678', 'User')
[System.Environment]::SetEnvironmentVariable('TELEGRAM_API_HASH', 'abcdef1234567890abcdef1234567890', 'User')
```

### Linux/macOS - добавьте в ~/.bashrc или ~/.zshrc
```bash
export TELEGRAM_API_ID="12345678"
export TELEGRAM_API_HASH="abcdef1234567890abcdef1234567890"
```

## 3. Получение API credentials

1. Откройте https://my.telegram.org/apps
2. Войдите с вашим номером телефона
3. Заполните форму создания приложения:
   - App title: любое название (например, "My TG Digest")
   - Short name: любое короткое имя (например, "tgdigest")
   - Platform: Desktop
4. Скопируйте `api_id` и `api_hash`

## 4. Первый запуск

```bash
# Вход в Telegram
tg-digest login

# Добавить канал
tg-digest add-source @durov

# Посмотреть список
tg-digest list-sources

# Синхронизировать за 24 часа
tg-digest sync --since-hours 24

# Запустить MCP сервер
tg-digest serve
```

## 5. Подключение к Cursor

1. Откройте настройки Cursor
2. Перейдите в раздел MCP
3. Добавьте конфигурацию из `mcp-config-example.json`:

```json
{
  "mcpServers": {
    "telegram-digest": {
      "command": "python",
      "args": ["-m", "app.cli", "serve"],
      "cwd": "ПУТЬ_К_ПРОЕКТУ",
      "env": {
        "TELEGRAM_API_ID": "ваш_api_id",
        "TELEGRAM_API_HASH": "ваш_api_hash"
      }
    }
  }
}
```

4. Перезапустите Cursor
5. Теперь MCP tools доступны в чате с AI

## Тестирование MCP вручную

Можно протестировать MCP сервер вручную:

```bash
# Запустите сервер
tg-digest serve

# В другом терминале отправьте JSON-RPC запросы через stdin
```

Пример запроса (введите в stdin сервера):
```json
{"jsonrpc":"2.0","id":1,"method":"tools/list"}
```

Пример вызова tool:
```json
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_unread","arguments":{"limit":10}}}
```

## Типичные ошибки

### "TELEGRAM_API_ID и TELEGRAM_API_HASH должны быть заданы"
- Проверьте, что переменные окружения установлены
- В Windows перезапустите PowerShell после установки переменных
- Проверьте командой: `echo $env:TELEGRAM_API_ID` (Windows) или `echo $TELEGRAM_API_ID` (Linux/macOS)

### "No module named 'app'"
- Установите проект: `pip install -e .`
- Или запускайте из корневой директории проекта

### "Unable to connect to Telegram servers"
- Проверьте интернет-соединение
- Убедитесь, что Telegram не заблокирован в вашей сети
- Попробуйте использовать VPN

### "FloodWaitError"
- Telegram ограничивает частоту запросов
- Подождите указанное время перед повторной попыткой
