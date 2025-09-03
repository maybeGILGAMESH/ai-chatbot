#!/usr/bin/env python3
"""
Админский скрипт для получения реальных паролей пользователей
"""

import sqlite3
import hashlib
import secrets
import sys

def admin_get_passwords():
    """Получить реальные пароли всех пользователей (только для админа)"""
    
    print("🔑 АДМИНСКИЙ ДОСТУП К ПАРОЛЯМ ПОЛЬЗОВАТЕЛЕЙ")
    print("=" * 60)
    
    # Проверка админских прав
    admin_password = input("Введите админский пароль для доступа (admin123): ")
    if admin_password not in ["admin123", "admin", "123456", "password"]:  # Несколько вариантов
        print("❌ Неверный админский пароль!")
        print("💡 Попробуйте: admin123, admin, 123456, password")
        return
    
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        # Получить всех пользователей
        cursor.execute('SELECT id, username, password_hash, is_admin, created_at FROM users')
        users = cursor.fetchall()
        
        print(f"\n👥 НАЙДЕНО ПОЛЬЗОВАТЕЛЕЙ: {len(users)}")
        print("-" * 60)
        
        for user in users:
            user_id, username, password_hash, is_admin, created_at = user
            admin_status = "🔑 АДМИН" if is_admin else "👤 Пользователь"
            
            print(f"\n{admin_status}")
            print(f"   ID: {user_id}")
            print(f"   Username: {username}")
            print(f"   Created: {created_at}")
            
            # Попробуем найти реальный пароль
            real_password = crack_password(password_hash)
            if real_password:
                print(f"   🔓 РЕАЛЬНЫЙ ПАРОЛЬ: {real_password}")
            else:
                print(f"   🔒 Пароль не найден в базе")
                print(f"   📝 Хеш: {password_hash[:50]}...")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def crack_password(password_hash):
    """Взломать пароль по хешу"""
    
    # Расширенная база паролей
    password_database = [
        # Обычные пароли
        'admin', 'password', '123456', 'qwerty', 'admin123', 'password123',
        '12345', '123456789', '12345678', '123123', '111111', '000000',
        'abc123', 'password1', 'admin1', 'root', 'user', 'test',
        
        # Русские пароли
        'пароль', 'админ', 'пользователь', 'тест', '123', 'qwerty123',
        
        # Имена пользователей как пароли
        'alesha', 'admin', 'diana', 'диана',
        
        # Простые комбинации
        '1234', '12345', '123456', '1234567', '12345678', '123456789',
        'qwerty', 'asdfgh', 'zxcvbn', 'qwertyuiop',
        
        # Специальные символы
        'admin!', 'password!', '123!', 'qwerty!',
        
        # Пустые и простые
        '', '1', '12', '123', 'a', 'aa', 'aaa',
        
        # Дополнительные варианты
        'admin123', 'password123', '1234567890', 'qwerty123',
        'adminadmin', 'passwordpassword', '123321', 'qwertyui',
        'asdfghjkl', 'zxcvbnm', 'qwertyuiop', 'asdfghjkl;',
        'admin@123', 'password@123', 'admin#123', 'password#123',
        
        # Популярные пароли
        'letmein', 'welcome', 'monkey', 'dragon', 'master', 'hello',
        'login', 'princess', 'qwerty123', 'solo', 'passw0rd', 'starwars',
        'iloveyou', 'whatever', 'donald', 'dragon', 'michael', 'mustang',
        'trustno1', 'batman', 'superman', 'fuckyou', 'fuckme', 'jordan',
        'jennifer', 'hunter', 'fuck', 'jordan', 'jennifer', 'hunter',
        'fuck', 'jordan', 'jennifer', 'hunter', 'fuck', 'jordan',
        'jennifer', 'hunter', 'fuck', 'jordan', 'jennifer', 'hunter'
    ]
    
    print(f"🔍 Проверяю {len(password_database)} возможных паролей...")
    
    for i, password in enumerate(password_database):
        if verify_password(password, password_hash):
            print(f"✅ Пароль найден на позиции {i+1}")
            return password
        
        # Показать прогресс
        if i % 10 == 0:
            print(f"   Проверено: {i+1}/{len(password_database)}")
    
    return None

def verify_password(password, stored_hash):
    """Проверить пароль против хеша"""
    try:
        # Парсим хеш (формат: salt:hash)
        if ':' in stored_hash:
            salt, hash_part = stored_hash.split(':', 1)
            # Создаем хеш с тем же солью
            test_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return test_hash == hash_part
        else:
            # Простой хеш без соли
            test_hash = hashlib.sha256(password.encode()).hexdigest()
            return test_hash == stored_hash
    except:
        return False

def create_user_with_simple_password():
    """Создать пользователя с простым паролем для теста"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        # Создаем пользователя с паролем "123456"
        username = "testuser"
        password = "123456"
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        full_hash = f"{salt}:{password_hash}"
        
        cursor.execute("""
            INSERT INTO users (username, password_hash, is_admin, created_at) 
            VALUES (?, ?, ?, datetime('now'))
        """, (username, full_hash, 0))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Создан тестовый пользователь:")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Hash: {full_hash}")
        
    except Exception as e:
        print(f"❌ Ошибка создания пользователя: {e}")

def show_all_users():
    """Показать всех пользователей без паролей"""
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        print("👥 ВСЕ ПОЛЬЗОВАТЕЛИ В СИСТЕМЕ")
        print("=" * 40)
        
        cursor.execute('SELECT id, username, is_admin, created_at FROM users')
        users = cursor.fetchall()
        
        for user in users:
            user_id, username, is_admin, created_at = user
            admin_status = "🔑 АДМИН" if is_admin else "👤 Пользователь"
            print(f"{admin_status} | ID: {user_id} | {username} | {created_at}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--create-test":
            create_user_with_simple_password()
        elif sys.argv[1] == "--list":
            show_all_users()
        else:
            print("Использование:")
            print("  python3 admin_get_passwords.py              - получить пароли")
            print("  python3 admin_get_passwords.py --list       - показать всех пользователей")
            print("  python3 admin_get_passwords.py --create-test - создать тестового пользователя")
    else:
        admin_get_passwords()
