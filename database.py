"""
Database module for AI Chatbot

This module handles database operations for storing chat history,
conversations, and user sessions.
"""

import sqlite3
import json
import uuid
import hashlib
import secrets
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class ChatDatabase:
    """Database manager for chat history and conversations."""
    
    def __init__(self, db_path: str = "chatbot.db"):
        """Initialize the database connection."""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    email TEXT,
                    telegram_id INTEGER UNIQUE,
                    is_admin BOOLEAN DEFAULT FALSE,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            ''')
            
            # Create user_sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Create conversations table (updated with user_id)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER,
                    title TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    settings TEXT,
                    message_count INTEGER DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Create messages table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id TEXT PRIMARY KEY,
                    conversation_id TEXT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    FOREIGN KEY (conversation_id) REFERENCES conversations (id)
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_messages_conversation_id 
                ON messages (conversation_id)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_messages_timestamp 
                ON messages (timestamp)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_conversations_updated_at 
                ON conversations (updated_at)
            ''')
            
            conn.commit()
    
    def create_conversation(self, title: str = None, settings: Dict = None) -> str:
        """Create a new conversation and return its ID."""
        conversation_id = str(uuid.uuid4())
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO conversations (id, title, settings)
                VALUES (?, ?, ?)
            ''', (conversation_id, title, json.dumps(settings) if settings else None))
            conn.commit()
        
        logger.info(f"Created new conversation: {conversation_id}")
        return conversation_id
    
    def add_message(self, conversation_id: str, role: str, content: str, metadata: Dict = None) -> str:
        """Add a message to a conversation."""
        message_id = str(uuid.uuid4())
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO messages (id, conversation_id, role, content, metadata)
                VALUES (?, ?, ?, ?, ?)
            ''', (message_id, conversation_id, role, content, json.dumps(metadata) if metadata else None))
            
            # Update conversation message count and timestamp
            cursor.execute('''
                UPDATE conversations 
                SET message_count = message_count + 1, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (conversation_id,))
            
            conn.commit()
        
        return message_id
    
    def get_conversation_messages(self, conversation_id: str, limit: int = None) -> List[Dict]:
        """Get messages from a conversation."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            query = '''
                SELECT id, role, content, timestamp, metadata
                FROM messages 
                WHERE conversation_id = ?
                ORDER BY timestamp ASC
            '''
            
            if limit:
                query += f' LIMIT {limit}'
            
            cursor.execute(query, (conversation_id,))
            rows = cursor.fetchall()
            
            messages = []
            for row in rows:
                messages.append({
                    'id': row[0],
                    'role': row[1],
                    'content': row[2],
                    'timestamp': row[3],
                    'metadata': json.loads(row[4]) if row[4] else None
                })
            
            return messages
    
    def get_conversations(self, limit: int = 50) -> List[Dict]:
        """Get list of conversations."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, title, created_at, updated_at, settings, message_count
                FROM conversations 
                ORDER BY updated_at DESC
                LIMIT ?
            ''', (limit,))
            rows = cursor.fetchall()
            
            conversations = []
            for row in rows:
                conversations.append({
                    'id': row[0],
                    'title': row[1],
                    'created_at': row[2],
                    'updated_at': row[3],
                    'settings': json.loads(row[4]) if row[4] else None,
                    'message_count': row[5]
                })
            
            return conversations
    
    def update_conversation_title(self, conversation_id: str, title: str):
        """Update conversation title."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE conversations 
                SET title = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (title, conversation_id))
            conn.commit()
    
    def delete_conversation(self, conversation_id: str):
        """Delete a conversation and all its messages."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM messages WHERE conversation_id = ?', (conversation_id,))
            cursor.execute('DELETE FROM conversations WHERE id = ?', (conversation_id,))
            conn.commit()
        
        logger.info(f"Deleted conversation: {conversation_id}")
    
    def generate_conversation_title(self, conversation_id: str) -> str:
        """Generate a title for conversation based on first few messages."""
        messages = self.get_conversation_messages(conversation_id, limit=5)
        
        if not messages:
            return "New Conversation"
        
        # Get first user message
        first_user_message = None
        for msg in messages:
            if msg['role'] == 'user':
                first_user_message = msg['content']
                break
        
        if not first_user_message:
            return "New Conversation"
        
        # Generate title from first message (truncate if too long)
        title = first_user_message.strip()
        if len(title) > 50:
            title = title[:47] + "..."
        
        return title
    
    # User management methods
    def hash_password(self, password: str) -> str:
        """Hash a password using SHA-256 with salt."""
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def verify_password(self, password: str, stored_hash: str) -> bool:
        """Verify a password against its hash."""
        try:
            salt, password_hash = stored_hash.split(':')
            return hashlib.sha256((password + salt).encode()).hexdigest() == password_hash
        except ValueError:
            return False
    
    def create_user(self, username: str, password: str, email: str = None, telegram_id: int = None, is_admin: bool = False) -> Optional[int]:
        """Create a new user."""
        try:
            password_hash = self.hash_password(password)
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (username, password_hash, email, telegram_id, is_admin)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, password_hash, email, telegram_id, is_admin))
                user_id = cursor.lastrowid
                logger.info(f"Created user: {username} (ID: {user_id})")
                return user_id
        except sqlite3.IntegrityError:
            logger.warning(f"User {username} already exists")
            return None
        except Exception as e:
            logger.error(f"Error creating user {username}: {e}")
            return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate a user and return user data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, username, password_hash, email, telegram_id, is_admin, is_active
                    FROM users WHERE username = ? AND is_active = TRUE
                ''', (username,))
                user = cursor.fetchone()
                
                if user and self.verify_password(password, user[2]):
                    # Update last login
                    cursor.execute('''
                        UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
                    ''', (user[0],))
                    
                    return {
                        'id': user[0],
                        'username': user[1],
                        'email': user[3],
                        'telegram_id': user[4],
                        'is_admin': bool(user[5]),
                        'is_active': bool(user[6])
                    }
                return None
        except Exception as e:
            logger.error(f"Error authenticating user {username}: {e}")
            return None
    
    def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict]:
        """Get user by Telegram ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, username, email, telegram_id, is_admin, is_active
                    FROM users WHERE telegram_id = ? AND is_active = TRUE
                ''', (telegram_id,))
                user = cursor.fetchone()
                
                if user:
                    return {
                        'id': user[0],
                        'username': user[1],
                        'email': user[2],
                        'telegram_id': user[3],
                        'is_admin': bool(user[4]),
                        'is_active': bool(user[5])
                    }
                return None
        except Exception as e:
            logger.error(f"Error getting user by telegram_id {telegram_id}: {e}")
            return None
    
    def link_telegram_account(self, user_id: int, telegram_id: int) -> bool:
        """Link a Telegram account to an existing user."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE users SET telegram_id = ? WHERE id = ?
                ''', (telegram_id, user_id))
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error linking telegram account: {e}")
            return False
    
    def create_session(self, user_id: int, expires_hours: int = 24) -> str:
        """Create a user session."""
        session_id = str(uuid.uuid4())
        expires_at = datetime.now().timestamp() + (expires_hours * 3600)
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO user_sessions (id, user_id, expires_at)
                    VALUES (?, ?, ?)
                ''', (session_id, user_id, expires_at))
                return session_id
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            return None
    
    def validate_session(self, session_id: str) -> Optional[Dict]:
        """Validate a session and return user data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT u.id, u.username, u.email, u.telegram_id, u.is_admin, u.is_active
                    FROM users u
                    JOIN user_sessions s ON u.id = s.user_id
                    WHERE s.id = ? AND s.expires_at > ? AND u.is_active = TRUE
                ''', (session_id, datetime.now().timestamp()))
                user = cursor.fetchone()
                
                if user:
                    return {
                        'id': user[0],
                        'username': user[1],
                        'email': user[2],
                        'telegram_id': user[3],
                        'is_admin': bool(user[4]),
                        'is_active': bool(user[5])
                    }
                return None
        except Exception as e:
            logger.error(f"Error validating session: {e}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a user session."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM user_sessions WHERE id = ?', (session_id,))
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error deleting session: {e}")
            return False
    
    def get_user_conversations(self, user_id: int) -> List[Dict]:
        """Get conversations for a specific user."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, title, created_at, updated_at, message_count
                    FROM conversations
                    WHERE user_id = ?
                    ORDER BY updated_at DESC
                ''', (user_id,))
                
                conversations = []
                for row in cursor.fetchall():
                    conversations.append({
                        'id': row[0],
                        'title': row[1],
                        'created_at': row[2],
                        'updated_at': row[3],
                        'message_count': row[4] or 0
                    })
                return conversations
        except Exception as e:
            logger.error(f"Error getting user conversations: {e}")
            return []
    
    def create_user_conversation(self, user_id: int, title: str = None) -> str:
        """Create a new conversation for a user."""
        conversation_id = str(uuid.uuid4())
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO conversations (id, user_id, title)
                    VALUES (?, ?, ?)
                ''', (conversation_id, user_id, title))
                logger.info(f"Created conversation {conversation_id} for user {user_id}")
                return conversation_id
        except Exception as e:
            logger.error(f"Error creating conversation: {e}")
            return None
    
    def get_conversation_stats(self) -> Dict:
        """Get database statistics."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total conversations
            cursor.execute('SELECT COUNT(*) FROM conversations')
            total_conversations = cursor.fetchone()[0]
            
            # Total messages
            cursor.execute('SELECT COUNT(*) FROM messages')
            total_messages = cursor.fetchone()[0]
            
            # Recent activity
            cursor.execute('''
                SELECT COUNT(*) FROM conversations 
                WHERE updated_at > datetime('now', '-7 days')
            ''')
            recent_conversations = cursor.fetchone()[0]
            
            return {
                'total_conversations': total_conversations,
                'total_messages': total_messages,
                'recent_conversations': recent_conversations
            }
    
    def search_conversations(self, query: str) -> List[Dict]:
        """Search conversations by content."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT c.id, c.title, c.created_at, c.updated_at, c.message_count
                FROM conversations c
                JOIN messages m ON c.id = m.conversation_id
                WHERE m.content LIKE ?
                ORDER BY c.updated_at DESC
            ''', (f'%{query}%',))
            rows = cursor.fetchall()
            
            conversations = []
            for row in rows:
                conversations.append({
                    'id': row[0],
                    'title': row[1],
                    'created_at': row[2],
                    'updated_at': row[3],
                    'message_count': row[4]
                })
            
            return conversations

# Global database instance
db = ChatDatabase()
