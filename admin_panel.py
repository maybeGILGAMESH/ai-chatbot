#!/usr/bin/env python3
"""
Админская панель для управления пользователями
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime

def admin_panel():
    """Главное меню админской панели"""
    
    print("🔑 АДМИНСКАЯ ПАНЕЛЬ")
    print("=" * 40)
    
    while True:
        print("\n📋 ДОСТУПНЫЕ ДЕЙСТВИЯ:")
        print("1. 👥 Показать всех пользователей")
        print("2. 🔄 Сбросить пароль пользователю")
        print("3. ➕ Создать нового пользователя")
        print("4. 🚫 Заблокировать пользователя")
        print("5. ✅ Разблокировать пользователя")
        print("6. 📊 Статистика системы")
        print("7. 💬 Просмотр чатов пользователей")
        print("0. ❌ Выход")
        
        choice = input("\nВыберите действие (0-7): ").strip()
        
        if choice == "1":
            show_all_users()
        elif choice == "2":
            reset_user_password()
        elif choice == "3":
            create_new_user()
        elif choice == "4":
            block_user()
        elif choice == "5":
            unblock_user()
        elif choice == "6":
            show_system_stats()
        elif choice == "7":
            view_user_chats()
        elif choice == "0":
            print("👋 До свидания!")
            break
        else:
            print("❌ Неверный выбор!")

def show_all_users():
    """Показать всех пользователей"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        print("\n👥 ВСЕ ПОЛЬЗОВАТЕЛИ")
        print("-" * 60)
        
        cursor.execute('''
            SELECT id, username, email, is_admin, is_active, created_at, last_login 
            FROM users ORDER BY created_at DESC
        ''')
        users = cursor.fetchall()
        
        for user in users:
            user_id, username, email, is_admin, is_active, created_at, last_login = user
            admin_status = "🔑 АДМИН" if is_admin else "👤 Пользователь"
            active_status = "✅ Активен" if is_active else "🚫 Заблокирован"
            last_login_str = last_login if last_login else "Никогда"
            
            print(f"{admin_status} | {active_status}")
            print(f"   ID: {user_id} | Username: {username}")
            print(f"   Email: {email or 'Не указан'}")
            print(f"   Создан: {created_at}")
            print(f"   Последний вход: {last_login_str}")
            print()
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def reset_user_password():
    """Сбросить пароль пользователю"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        # Показать пользователей
        cursor.execute('SELECT id, username FROM users')
        users = cursor.fetchall()
        
        print("\n👥 ВЫБЕРИТЕ ПОЛЬЗОВАТЕЛЯ:")
        for user in users:
            print(f"   {user[0]}. {user[1]}")
        
        user_id = input("\nВведите ID пользователя: ").strip()
        new_password = input("Введите новый пароль: ").strip()
        
        if not new_password:
            print("❌ Пароль не может быть пустым!")
            return
        
        # Хешируем новый пароль
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((new_password + salt).encode()).hexdigest()
        full_hash = f"{salt}:{password_hash}"
        
        # Обновляем пароль
        cursor.execute('''
            UPDATE users SET password_hash = ? WHERE id = ?
        ''', (full_hash, user_id))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"✅ Пароль для пользователя ID {user_id} успешно сброшен!")
            print(f"🔓 Новый пароль: {new_password}")
        else:
            print("❌ Пользователь не найден!")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def create_new_user():
    """Создать нового пользователя"""
    try:
        username = input("Введите имя пользователя: ").strip()
        password = input("Введите пароль: ").strip()
        email = input("Введите email (необязательно): ").strip()
        is_admin = input("Сделать админом? (y/n): ").strip().lower() == 'y'
        
        if not username or not password:
            print("❌ Имя пользователя и пароль обязательны!")
            return
        
        # Хешируем пароль
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        full_hash = f"{salt}:{password_hash}"
        
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO users (username, password_hash, email, is_admin, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, full_hash, email or None, is_admin, datetime.now().isoformat()))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        admin_status = "Админ" if is_admin else "Пользователь"
        print(f"✅ Пользователь создан!")
        print(f"   ID: {user_id}")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Роль: {admin_status}")
        
    except sqlite3.IntegrityError:
        print("❌ Пользователь с таким именем уже существует!")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def block_user():
    """Заблокировать пользователя"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username FROM users WHERE is_active = 1')
        users = cursor.fetchall()
        
        print("\n👥 АКТИВНЫЕ ПОЛЬЗОВАТЕЛИ:")
        for user in users:
            print(f"   {user[0]}. {user[1]}")
        
        user_id = input("\nВведите ID пользователя для блокировки: ").strip()
        
        cursor.execute('UPDATE users SET is_active = 0 WHERE id = ?', (user_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"✅ Пользователь ID {user_id} заблокирован!")
        else:
            print("❌ Пользователь не найден!")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def unblock_user():
    """Разблокировать пользователя"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username FROM users WHERE is_active = 0')
        users = cursor.fetchall()
        
        print("\n👥 ЗАБЛОКИРОВАННЫЕ ПОЛЬЗОВАТЕЛИ:")
        for user in users:
            print(f"   {user[0]}. {user[1]}")
        
        user_id = input("\nВведите ID пользователя для разблокировки: ").strip()
        
        cursor.execute('UPDATE users SET is_active = 1 WHERE id = ?', (user_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"✅ Пользователь ID {user_id} разблокирован!")
        else:
            print("❌ Пользователь не найден!")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def show_system_stats():
    """Показать статистику системы"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        print("\n📊 СТАТИСТИКА СИСТЕМЫ")
        print("-" * 40)
        
        # Пользователи
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
        active_users = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM users WHERE is_admin = 1')
        admin_users = cursor.fetchone()[0]
        
        # Чаты
        cursor.execute('SELECT COUNT(*) FROM conversations')
        total_conversations = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM messages')
        total_messages = cursor.fetchone()[0]
        
        print(f"👥 Пользователи:")
        print(f"   Всего: {total_users}")
        print(f"   Активных: {active_users}")
        print(f"   Админов: {admin_users}")
        print(f"   Заблокированных: {total_users - active_users}")
        
        print(f"\n💬 Чаты:")
        print(f"   Всего диалогов: {total_conversations}")
        print(f"   Всего сообщений: {total_messages}")
        
        # Последняя активность
        cursor.execute('SELECT MAX(created_at) FROM conversations')
        last_conversation = cursor.fetchone()[0]
        
        cursor.execute('SELECT MAX(last_login) FROM users')
        last_login = cursor.fetchone()[0]
        
        print(f"\n⏰ Последняя активность:")
        print(f"   Последний чат: {last_conversation or 'Нет'}")
        print(f"   Последний вход: {last_login or 'Нет'}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def view_user_chats():
    """Просмотр чатов пользователей"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username FROM users')
        users = cursor.fetchall()
        
        print("\n👥 ВЫБЕРИТЕ ПОЛЬЗОВАТЕЛЯ:")
        for user in users:
            print(f"   {user[0]}. {user[1]}")
        
        user_id = input("\nВведите ID пользователя: ").strip()
        
        # Получить чаты пользователя
        cursor.execute('''
            SELECT id, title, created_at, message_count
            FROM conversations 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        ''', (user_id,))
        
        conversations = cursor.fetchall()
        
        if conversations:
            print(f"\n💬 ЧАТЫ ПОЛЬЗОВАТЕЛЯ ID {user_id}:")
            print("-" * 50)
            
            for conv in conversations:
                conv_id, title, created_at, message_count = conv
                print(f"📝 {title}")
                print(f"   ID: {conv_id[:8]}...")
                print(f"   Создан: {created_at}")
                print(f"   Сообщений: {message_count or 0}")
                print()
        else:
            print("❌ У пользователя нет чатов!")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    admin_panel()
