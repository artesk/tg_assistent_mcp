"""Telegram client module using Telethon"""
import os
from datetime import datetime, timedelta
from typing import Optional, Tuple
from telethon import TelegramClient
from telethon.tl.types import Channel, Chat, User
from telethon.tl.functions.messages import GetHistoryRequest


class TelegramManager:
    def __init__(self, session_file: str = "./data/telegram.session"):
        api_id = os.getenv("TELEGRAM_API_ID")
        api_hash = os.getenv("TELEGRAM_API_HASH")
        
        if not api_id or not api_hash:
            raise ValueError("TELEGRAM_API_ID и TELEGRAM_API_HASH должны быть заданы в переменных окружения")
        
        self.client = TelegramClient(session_file, int(api_id), api_hash)
    
    async def login(self):
        """Interactive login"""
        await self.client.start()
        print("✓ Успешный вход в Telegram")
    
    async def resolve_peer(self, username_or_link: str) -> Tuple[str, str, Optional[str]]:
        """
        Resolve peer from username or link
        Returns: (peer_id, title, username)
        """
        # Clean input
        username = username_or_link.strip()
        if username.startswith("https://t.me/"):
            username = username.replace("https://t.me/", "")
        if username.startswith("@"):
            username = username[1:]
        
        entity = await self.client.get_entity(username)
        
        peer_id = str(entity.id)
        
        if isinstance(entity, Channel):
            title = entity.title
            username_result = entity.username
        elif isinstance(entity, Chat):
            title = entity.title
            username_result = None
        elif isinstance(entity, User):
            title = f"{entity.first_name or ''} {entity.last_name or ''}".strip()
            username_result = entity.username
        else:
            title = "Unknown"
            username_result = None
        
        return peer_id, title, username_result
    
    async def fetch_messages(self, peer_id: str, username: Optional[str], 
                            since_hours: int, limit: int = 1000):
        """
        Fetch messages from a peer
        Returns: list of (message_id, date, text, permalink)
        """
        entity = await self.client.get_entity(int(peer_id))
        
        since_date = datetime.now() - timedelta(hours=since_hours)
        
        messages = []
        async for message in self.client.iter_messages(entity, limit=limit):
            if message.date < since_date:
                break
            
            text = message.message or ""
            
            # Generate permalink
            permalink = None
            if username and message.id:
                permalink = f"https://t.me/{username}/{message.id}"
            
            messages.append({
                'tg_message_id': message.id,
                'date': message.date,
                'text': text,
                'permalink': permalink
            })
        
        return messages
    
    async def close(self):
        """Close client connection"""
        await self.client.disconnect()
