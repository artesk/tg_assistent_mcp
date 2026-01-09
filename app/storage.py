"""SQLite storage module"""
import sqlite3
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime


class Storage:
    def __init__(self, db_path: str = "./data/app.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY,
                tg_peer_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                username TEXT NULL,
                enabled INTEGER NOT NULL DEFAULT 1
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                source_id INTEGER NOT NULL REFERENCES sources(id),
                tg_message_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                text TEXT NOT NULL,
                permalink TEXT NULL,
                is_read INTEGER NOT NULL DEFAULT 0,
                UNIQUE(source_id, tg_message_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_source(self, tg_peer_id: str, title: str, username: Optional[str]) -> int:
        """Add or update a source"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO sources (tg_peer_id, title, username, enabled)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(tg_peer_id) DO UPDATE SET
                title = excluded.title,
                username = excluded.username
        """, (tg_peer_id, title, username))
        
        source_id = cursor.lastrowid
        if source_id == 0:
            cursor.execute("SELECT id FROM sources WHERE tg_peer_id = ?", (tg_peer_id,))
            source_id = cursor.fetchone()[0]
        
        conn.commit()
        conn.close()
        return source_id
    
    def get_sources(self, enabled_only: bool = False) -> List[Dict[str, Any]]:
        """Get all sources"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT id, tg_peer_id, title, username, enabled FROM sources"
        if enabled_only:
            query += " WHERE enabled = 1"
        
        cursor.execute(query)
        sources = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return sources
    
    def add_message(self, source_id: int, tg_message_id: int, date: datetime, 
                   text: str, permalink: Optional[str]):
        """Add a message (ignore if exists)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        date_iso = date.isoformat()
        
        cursor.execute("""
            INSERT OR IGNORE INTO messages 
            (source_id, tg_message_id, date, text, permalink, is_read)
            VALUES (?, ?, ?, ?, ?, 0)
        """, (source_id, tg_message_id, date_iso, text, permalink))
        
        conn.commit()
        conn.close()
    
    def get_unread_messages(self, source_ids: Optional[List[int]] = None,
                           limit: int = 500, since: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get unread messages"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = """
            SELECT m.source_id, s.title as source_title, m.tg_message_id, 
                   m.date, m.text, m.permalink
            FROM messages m
            JOIN sources s ON m.source_id = s.id
            WHERE m.is_read = 0
        """
        params = []
        
        if source_ids:
            placeholders = ','.join('?' * len(source_ids))
            query += f" AND m.source_id IN ({placeholders})"
            params.extend(source_ids)
        
        if since:
            query += " AND m.date >= ?"
            params.append(since)
        
        query += " ORDER BY m.date DESC LIMIT ?"
        params.append(min(limit, 2000))
        
        cursor.execute(query, params)
        messages = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return messages
    
    def get_context_messages(self, source_id: int, tg_message_id: int,
                            before: int = 2, after: int = 1) -> List[Dict[str, Any]]:
        """Get messages around a specific message"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = """
            SELECT m.source_id, s.title as source_title, m.tg_message_id,
                   m.date, m.text, m.permalink
            FROM messages m
            JOIN sources s ON m.source_id = s.id
            WHERE m.source_id = ?
            AND m.tg_message_id BETWEEN ? AND ?
            ORDER BY m.tg_message_id
        """
        
        cursor.execute(query, (
            source_id,
            tg_message_id - before,
            tg_message_id + after
        ))
        
        messages = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return messages
    
    def mark_read(self, source_ids: Optional[List[int]] = None,
                 until: Optional[str] = None) -> int:
        """Mark messages as read"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "UPDATE messages SET is_read = 1 WHERE is_read = 0"
        params = []
        
        if source_ids:
            placeholders = ','.join('?' * len(source_ids))
            query += f" AND source_id IN ({placeholders})"
            params.extend(source_ids)
        
        if until:
            query += " AND date <= ?"
            params.append(until)
        
        cursor.execute(query, params)
        updated = cursor.rowcount
        
        conn.commit()
        conn.close()
        return updated
