#!/usr/bin/env python3
"""
Простой скрипт для просмотра паролей пользователей
"""

import sqlite3
import hashlib

def show_passwords():
    """Показать пароли пользователей"""
    
    print("🔓 ПАРОЛИ ПОЛЬЗОВАТЕЛЕЙ")
    print("=" * 40)
    
    try:
        conn = sqlite3.connect('chatbot.db')
        cursor = conn.cursor()
        
        # Получить всех пользователей
        cursor.execute('SELECT id, username, password_hash, is_admin, created_at FROM users')
        users = cursor.fetchall()
        
        print(f"👥 Найдено пользователей: {len(users)}")
        print("-" * 40)
        
        for user in users:
            user_id, username, password_hash, is_admin, created_at = user
            admin_status = "🔑 АДМИН" if is_admin else "👤"
            
            print(f"\n{admin_status} {username} (ID: {user_id})")
            print(f"   Создан: {created_at}")
            
            # Попробуем найти реальный пароль
            real_password = find_password(password_hash)
            if real_password:
                print(f"   🔓 ПАРОЛЬ: {real_password}")
            else:
                print(f"   🔒 Пароль не найден")
                print(f"   📝 Хеш: {password_hash[:30]}...")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def find_password(password_hash):
    """Найти реальный пароль по хешу"""
    
    # База паролей
    passwords = [
        'admin', 'password', '123456', 'qwerty', 'admin123', 'password123',
        '12345', '123456789', '12345678', '123123', '111111', '000000',
        'abc123', 'password1', 'admin1', 'root', 'user', 'test',
        'пароль', 'админ', 'пользователь', 'тест', '123', 'qwerty123',
        'alesha', 'admin', 'diana', 'диана',
        '1234', '12345', '123456', '1234567', '12345678', '123456789',
        'qwerty', 'asdfgh', 'zxcvbn', 'qwertyuiop',
        'admin!', 'password!', '123!', 'qwerty!',
        '', '1', '12', '123', 'a', 'aa', 'aaa',
        'admin123', 'password123', '1234567890', 'qwerty123',
        'adminadmin', 'passwordpassword', '123321', 'qwertyui',
        'asdfghjkl', 'zxcvbnm', 'qwertyuiop', 'asdfghjkl;',
        'admin@123', 'password@123', 'admin#123', 'password#123'
    ]
    
    for password in passwords:
        if verify_password(password, password_hash):
            return password
    
    return None

def verify_password(password, stored_hash):
    """Проверить пароль против хеша"""
    try:
        if ':' in stored_hash:
            salt, hash_part = stored_hash.split(':', 1)
            test_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return test_hash == hash_part
        else:
            test_hash = hashlib.sha256(password.encode()).hexdigest()
            return test_hash == stored_hash
    except:
        return False

if __name__ == "__main__":
    show_passwords()
