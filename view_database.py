#!/usr/bin/env python3
"""
Скрипт для просмотра данных из базы данных чатбота
"""

import sqlite3
import sys
from datetime import datetime

def view_database():
    """Просмотр всех данных в базе данных"""
    
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        print("🗄️  БАЗА ДАННЫХ AI CHATBOT")
        print("=" * 60)
        
        # Показать все таблицы
        print("\n📋 ТАБЛИЦЫ В БАЗЕ ДАННЫХ:")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        for table in tables:
            print(f"   • {table[0]}")
        
        # Пользователи
        print("\n👥 ПОЛЬЗОВАТЕЛИ:")
        cursor.execute("SELECT id, username, is_admin, created_at FROM users")
        users = cursor.fetchall()
        if users:
            for user in users:
                admin_status = "🔑 АДМИН" if user[2] else "👤 Пользователь"
                print(f"   {admin_status} | ID: {user[0]} | Username: {user[1]} | Создан: {user[3]}")
        else:
            print("   Нет пользователей")
        
        # Сессии пользователей
        print("\n🔐 АКТИВНЫЕ СЕССИИ:")
        cursor.execute("SELECT user_id, session_id, created_at FROM user_sessions")
        sessions = cursor.fetchall()
        if sessions:
            for session in sessions:
                print(f"   User ID: {session[0]} | Session: {session[1][:20]}... | Создана: {session[2]}")
        else:
            print("   Нет активных сессий")
        
        # Чат-сессии
        print("\n💬 ЧАТ-СЕССИИ:")
        cursor.execute("SELECT id, user_id, title, created_at FROM conversations ORDER BY created_at DESC LIMIT 10")
        conversations = cursor.fetchall()
        if conversations:
            for conv in conversations:
                user_info = f"User {conv[1]}" if conv[1] else "Анонимный"
                print(f"   📝 {conv[2]} | {user_info} | ID: {conv[0][:8]}... | {conv[3]}")
        else:
            print("   Нет чат-сессий")
        
        # Сообщения
        print("\n💭 ПОСЛЕДНИЕ СООБЩЕНИЯ:")
        cursor.execute("""
            SELECT m.conversation_id, m.role, m.content, m.created_at, c.title 
            FROM messages m 
            LEFT JOIN conversations c ON m.conversation_id = c.id 
            ORDER BY m.created_at DESC LIMIT 10
        """)
        messages = cursor.fetchall()
        if messages:
            for msg in messages:
                role_emoji = "👤" if msg[1] == "user" else "🤖"
                content_preview = msg[2][:60] + "..." if len(msg[2]) > 60 else msg[2]
                chat_title = msg[4] or "Без названия"
                print(f"   {role_emoji} [{chat_title[:20]}] {content_preview}")
                print(f"      Chat ID: {msg[0][:8]}... | {msg[3]}")
                print()
        else:
            print("   Нет сообщений")
        
        # Статистика
        print("\n📊 СТАТИСТИКА:")
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM conversations")
        conv_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM messages")
        msg_count = cursor.fetchone()[0]
        
        print(f"   👥 Пользователей: {user_count}")
        print(f"   💬 Чат-сессий: {conv_count}")
        print(f"   💭 Сообщений: {msg_count}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при чтении базы данных: {e}")

def view_user_chats(user_id=None):
    """Просмотр чатов конкретного пользователя"""
    
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        if user_id:
            print(f"\n👤 ЧАТЫ ПОЛЬЗОВАТЕЛЯ ID: {user_id}")
            cursor.execute("SELECT id, title, created_at FROM conversations WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
        else:
            print(f"\n👤 ВСЕ ЧАТЫ ПОЛЬЗОВАТЕЛЕЙ")
            cursor.execute("SELECT id, user_id, title, created_at FROM conversations ORDER BY created_at DESC")
        
        conversations = cursor.fetchall()
        
        if conversations:
            for conv in conversations:
                if user_id:
                    conv_id, title, created = conv
                    user_info = f"User {user_id}"
                else:
                    conv_id, user_id_conv, title, created = conv
                    user_info = f"User {user_id_conv}"
                
                print(f"\n📝 {title}")
                print(f"   👤 {user_info} | ID: {conv_id[:8]}... | {created}")
                
                # Получить сообщения из этого чата
                cursor.execute("SELECT role, content, created_at FROM messages WHERE conversation_id = ? ORDER BY created_at", (conv_id,))
                messages = cursor.fetchall()
                
                for msg in messages:
                    role_emoji = "👤" if msg[0] == "user" else "🤖"
                    content_preview = msg[1][:100] + "..." if len(msg[1]) > 100 else msg[1]
                    print(f"   {role_emoji} {content_preview}")
                    print(f"      {msg[2]}")
        else:
            print("   Нет чатов")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--user":
            user_id = sys.argv[2] if len(sys.argv) > 2 else None
            view_user_chats(user_id)
        else:
            print("Использование: python3 view_database.py [--user USER_ID]")
    else:
        view_database()
