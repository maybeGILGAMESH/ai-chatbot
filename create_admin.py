#!/usr/bin/env python3
"""
Script to create an admin user for the AI Chatbot system.

This script creates the first admin user in the database.
"""

import sys
import getpass
from database import ChatDatabase

def create_admin():
    """Create an admin user."""
    print("🤖 AI Chatbot - Создание администратора")
    print("=" * 50)
    
    # Get admin credentials
    username = input("Введите имя пользователя администратора: ").strip()
    if not username:
        print("❌ Имя пользователя не может быть пустым!")
        return False
    
    email = input("Введите email администратора (необязательно): ").strip()
    if not email:
        email = None
    
    password = getpass.getpass("Введите пароль: ")
    if len(password) < 6:
        print("❌ Пароль должен содержать минимум 6 символов!")
        return False
    
    confirm_password = getpass.getpass("Подтвердите пароль: ")
    if password != confirm_password:
        print("❌ Пароли не совпадают!")
        return False
    
    # Create database connection
    db = ChatDatabase()
    
    # Check if admin already exists
    try:
        # Try to authenticate with the username
        existing_user = db.authenticate_user(username, password)
        if existing_user:
            print("✅ Пользователь с таким именем уже существует!")
            return True
    except:
        pass
    
    # Create admin user
    user_id = db.create_user(
        username=username,
        password=password,
        email=email,
        is_admin=True
    )
    
    if user_id:
        print(f"✅ Администратор '{username}' успешно создан!")
        print(f"🆔 ID пользователя: {user_id}")
        print("\n📋 Информация для входа:")
        print(f"   Имя пользователя: {username}")
        print(f"   Email: {email or 'Не указан'}")
        print(f"   Права: Администратор")
        print("\n🔗 Теперь вы можете:")
        print("   • Войти в веб-интерфейс: http://localhost:5000")
        print("   • Настроить Telegram бота")
        print("   • Управлять пользователями через админ-панель")
        return True
    else:
        print("❌ Ошибка при создании администратора!")
        return False

def main():
    """Main function."""
    try:
        success = create_admin()
        if success:
            print("\n🎉 Настройка завершена успешно!")
        else:
            print("\n💥 Настройка завершена с ошибками!")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Создание администратора отменено пользователем.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Неожиданная ошибка: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
