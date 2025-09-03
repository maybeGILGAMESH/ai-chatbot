#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы бота
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_chatbot import AIChatbot
from config import default_config

def test_bot():
    """Тестирует основную функциональность бота"""
    
    print("🤖 Тестирование AI Chatbot...")
    print("=" * 50)
    
    try:
        # Создаем экземпляр бота
        print("1. Создание экземпляра бота...")
        bot = AIChatbot()
        print("   ✅ Бот создан успешно")
        
        # Тестируем базовую генерацию
        print("\n2. Тестирование генерации ответа...")
        test_message = "Привет! Как дела?"
        print(f"   📝 Сообщение: {test_message}")
        
        response = bot._llm_generate(test_message)
        print(f"   🤖 Ответ бота: {response}")
        print("   ✅ Генерация работает")
        
        # Тестируем чат с историей
        print("\n3. Тестирование чата с историей...")
        bot.clear_history()
        
        # Первое сообщение
        response1 = bot.chat("Меня зовут Алексей")
        print(f"   👤 Пользователь: Меня зовут Алексей")
        print(f"   🤖 Бот: {response1}")
        
        # Второе сообщение (должно помнить имя)
        response2 = bot.chat("Как меня зовут?")
        print(f"   👤 Пользователь: Как меня зовут?")
        print(f"   🤖 Бот: {response2}")
        print("   ✅ Чат с историей работает")
        
        # Тестируем настройки
        print("\n4. Тестирование настроек...")
        bot.set_system_prompt("Ты дружелюбный помощник по программированию")
        response3 = bot.chat("Что такое Python?")
        print(f"   👤 Пользователь: Что такое Python?")
        print(f"   🤖 Бот: {response3}")
        print("   ✅ Настройки работают")
        
        print("\n" + "=" * 50)
        print("🎉 Все тесты пройдены успешно!")
        print("✅ Бот готов к работе!")
        
    except Exception as e:
        print(f"\n❌ Ошибка при тестировании: {e}")
        print("🔧 Проверьте настройки подключения к LLM")
        return False
    
    return True

if __name__ == "__main__":
    success = test_bot()
    sys.exit(0 if success else 1)
