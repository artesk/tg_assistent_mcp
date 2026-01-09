"""CLI commands for Telegram Digest MCP"""
import asyncio
import sys
from pathlib import Path
from app.telegram import TelegramManager
from app.storage import Storage
from app.mcp_server import serve


def ensure_data_dir():
    """Ensure data directory exists"""
    Path("./data").mkdir(exist_ok=True)


def login():
    """Login to Telegram"""
    ensure_data_dir()
    
    async def _login():
        try:
            tg = TelegramManager()
            await tg.login()
            await tg.close()
        except Exception as e:
            print(f"✗ Ошибка при входе: {e}")
            sys.exit(1)
    
    asyncio.run(_login())


def add_source(username_or_link: str):
    """Add a Telegram source"""
    ensure_data_dir()
    
    async def _add():
        try:
            tg = TelegramManager()
            await tg.client.start()
            
            peer_id, title, username = await tg.resolve_peer(username_or_link)
            
            storage = Storage()
            source_id = storage.add_source(peer_id, title, username)
            
            print(f"✓ Источник добавлен: {title}")
            print(f"  ID: {source_id}")
            print(f"  Username: {username or 'N/A'}")
            
            await tg.close()
        except Exception as e:
            print(f"✗ Ошибка при добавлении источника: {e}")
            sys.exit(1)
    
    asyncio.run(_add())


def list_sources():
    """List all sources"""
    ensure_data_dir()
    
    try:
        storage = Storage()
        sources = storage.get_sources()
        
        if not sources:
            print("Нет добавленных источников")
            return
        
        print("\n╔═══════════════════════════════════════════════════════════════╗")
        print("║                      Список источников                        ║")
        print("╠═══════════════════════════════════════════════════════════════╣")
        
        for source in sources:
            enabled_status = "✓" if source['enabled'] else "✗"
            username_display = f"@{source['username']}" if source['username'] else "без username"
            print(f"║ [{enabled_status}] ID {source['id']:3d}: {source['title'][:35]:35s} │ {username_display:20s} ║")
        
        print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    except Exception as e:
        print(f"✗ Ошибка при получении списка источников: {e}")
        sys.exit(1)


def sync(since_hours: int):
    """Synchronize messages from sources"""
    ensure_data_dir()
    
    async def _sync():
        try:
            storage = Storage()
            sources = storage.get_sources(enabled_only=True)
            
            if not sources:
                print("Нет активных источников для синхронизации")
                return
            
            tg = TelegramManager()
            await tg.client.start()
            
            print(f"Синхронизация за последние {since_hours} часов...\n")
            
            total_messages = 0
            
            for source in sources:
                print(f"  {source['title']}...", end=" ", flush=True)
                
                try:
                    messages = await tg.fetch_messages(
                        source['tg_peer_id'],
                        source['username'],
                        since_hours
                    )
                    
                    for msg in messages:
                        storage.add_message(
                            source['id'],
                            msg['tg_message_id'],
                            msg['date'],
                            msg['text'],
                            msg['permalink']
                        )
                    
                    print(f"✓ {len(messages)} сообщений")
                    total_messages += len(messages)
                
                except Exception as e:
                    print(f"✗ Ошибка: {e}")
            
            print(f"\n✓ Синхронизировано {total_messages} сообщений из {len(sources)} источников")
            
            await tg.close()
        
        except Exception as e:
            print(f"✗ Ошибка при синхронизации: {e}")
            sys.exit(1)
    
    asyncio.run(_sync())


def main():
    """Main CLI entry point"""
    if len(sys.argv) < 2:
        print("Telegram Digest MCP")
        print("\nДоступные команды:")
        print("  login                           - Вход в Telegram")
        print("  add-source <@username_or_link>  - Добавить источник")
        print("  list-sources                    - Список источников")
        print("  sync --since-hours N            - Синхронизировать сообщения")
        print("  serve                           - Запустить MCP server")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "login":
        login()
    
    elif command == "add-source":
        if len(sys.argv) < 3:
            print("✗ Укажите username или ссылку на канал")
            sys.exit(1)
        add_source(sys.argv[2])
    
    elif command == "list-sources":
        list_sources()
    
    elif command == "sync":
        if len(sys.argv) < 4 or sys.argv[2] != "--since-hours":
            print("✗ Использование: sync --since-hours N")
            sys.exit(1)
        try:
            hours = int(sys.argv[3])
            sync(hours)
        except ValueError:
            print("✗ Количество часов должно быть числом")
            sys.exit(1)
    
    elif command == "serve":
        serve()
    
    else:
        print(f"✗ Неизвестная команда: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
