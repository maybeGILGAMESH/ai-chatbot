#!/usr/bin/env python3
"""
Telegram Bot for AI Chatbot

This module handles Telegram bot functionality with user authentication,
chat synchronization, and conversation management.
"""

import os
import logging
import asyncio
from typing import Dict, Optional, List
from datetime import datetime

import telegram
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, filters
)

from ai_chatbot import AIChatbot
from database import ChatDatabase

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramChatbot:
    """Telegram bot for AI Chatbot with user management and chat sync."""
    
    def __init__(self, token: str, llm_url: str, llm_model: str, api_key: str):
        self.token = token
        self.db = ChatDatabase()
        self.ai_chatbot = AIChatbot(llm_url, llm_model, api_key)
        
        # User states for conversation flow
        self.user_states: Dict[int, Dict] = {}
        
        # Initialize bot
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup command and message handlers."""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("login", self.login_command))
        self.application.add_handler(CommandHandler("register", self.register_command))
        self.application.add_handler(CommandHandler("profile", self.profile_command))
        self.application.add_handler(CommandHandler("conversations", self.conversations_command))
        self.application.add_handler(CommandHandler("newchat", self.new_chat_command))
        self.application.add_handler(CommandHandler("logout", self.logout_command))
        self.application.add_handler(CommandHandler("admin", self.admin_command))
        
        # Callback query handler for inline keyboards
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Message handler for chat messages
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user_id = update.effective_user.id
        username = update.effective_user.username or update.effective_user.first_name
        
        # Check if user exists in database
        user = self.db.get_user_by_telegram_id(user_id)
        
        if user:
            # User is registered
            welcome_text = f"""
🤖 Добро пожаловать, {user['username']}!

Вы уже зарегистрированы в системе AI Chatbot.
Ваши чаты синхронизированы с веб-версией.

📋 Доступные команды:
/help - Справка
/profile - Профиль
/conversations - Мои чаты
/newchat - Новый чат
/logout - Выйти

Просто напишите сообщение, чтобы начать общение с AI!
            """
            
            # Initialize user state
            self.user_states[user_id] = {
                'user_data': user,
                'current_conversation': None,
                'waiting_for': None
            }
            
        else:
            # New user
            welcome_text = f"""
🤖 Привет, {username}!

Добро пожаловать в AI Chatbot! 

Для начала работы вам нужно:
1️⃣ Зарегистрироваться или войти в существующий аккаунт
2️⃣ Связать Telegram с веб-версией

📋 Команды:
/register - Регистрация
/login - Вход
/help - Справка

После регистрации ваши чаты будут синхронизированы между Telegram и веб-версией!
            """
        
        await update.message.reply_text(welcome_text)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_text = """
🤖 AI Chatbot - Справка

📋 Основные команды:
/start - Начать работу
/help - Эта справка
/profile - Мой профиль
/conversations - Список чатов
/newchat - Создать новый чат
/logout - Выйти из аккаунта

🔐 Аутентификация:
/register - Регистрация нового пользователя
/login - Вход в существующий аккаунт

👑 Админские команды (только для админов):
/admin - Админская панель

💬 Как использовать:
1. Зарегистрируйтесь или войдите
2. Создайте новый чат или выберите существующий
3. Просто пишите сообщения - AI будет отвечать!

🔄 Синхронизация:
Все ваши чаты автоматически синхронизируются с веб-версией по адресу:
http://localhost:5000

❓ Нужна помощь? Обратитесь к администратору.
        """
        await update.message.reply_text(help_text)
    
    async def register_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /register command."""
        user_id = update.effective_user.id
        
        # Check if user already exists
        existing_user = self.db.get_user_by_telegram_id(user_id)
        if existing_user:
            await update.message.reply_text("❌ Вы уже зарегистрированы! Используйте /login для входа.")
            return
        
        # Set state to wait for username
        self.user_states[user_id] = {
            'waiting_for': 'username',
            'temp_data': {}
        }
        
        await update.message.reply_text(
            "📝 Регистрация нового пользователя\n\n"
            "Введите желаемое имя пользователя:"
        )
    
    async def login_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /login command."""
        user_id = update.effective_user.id
        
        # Check if user already logged in
        if user_id in self.user_states and 'user_data' in self.user_states[user_id]:
            await update.message.reply_text("✅ Вы уже вошли в систему!")
            return
        
        # Set state to wait for username
        self.user_states[user_id] = {
            'waiting_for': 'login_username',
            'temp_data': {}
        }
        
        await update.message.reply_text(
            "🔐 Вход в систему\n\n"
            "Введите имя пользователя:"
        )
    
    async def profile_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /profile command."""
        user_id = update.effective_user.id
        
        if user_id not in self.user_states or 'user_data' not in self.user_states[user_id]:
            await update.message.reply_text("❌ Сначала войдите в систему: /login")
            return
        
        user_data = self.user_states[user_id]['user_data']
        
        profile_text = f"""
👤 Ваш профиль:

🆔 ID: {user_data['id']}
👤 Имя: {user_data['username']}
📧 Email: {user_data['email'] or 'Не указан'}
🔗 Telegram: @{update.effective_user.username or 'Не указан'}
👑 Админ: {'Да' if user_data['is_admin'] else 'Нет'}

📊 Статистика:
💬 Чатов: {len(self.db.get_user_conversations(user_data['id']))}
        """
        
        await update.message.reply_text(profile_text)
    
    async def conversations_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /conversations command."""
        user_id = update.effective_user.id
        
        if user_id not in self.user_states or 'user_data' not in self.user_states[user_id]:
            await update.message.reply_text("❌ Сначала войдите в систему: /login")
            return
        
        user_data = self.user_states[user_id]['user_data']
        conversations = self.db.get_user_conversations(user_data['id'])
        
        if not conversations:
            await update.message.reply_text(
                "📭 У вас пока нет чатов.\n\n"
                "Используйте /newchat для создания нового чата или просто напишите сообщение!"
            )
            return
        
        # Create inline keyboard with conversations
        keyboard = []
        for conv in conversations[:10]:  # Limit to 10 conversations
            title = conv['title'] or f"Чат {conv['id'][:8]}"
            keyboard.append([
                InlineKeyboardButton(
                    f"💬 {title}",
                    callback_data=f"select_conv_{conv['id']}"
                )
            ])
        
        keyboard.append([InlineKeyboardButton("➕ Новый чат", callback_data="new_conversation")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"📋 Ваши чаты ({len(conversations)}):\n\n"
            "Выберите чат для продолжения:",
            reply_markup=reply_markup
        )
    
    async def new_chat_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /newchat command."""
        user_id = update.effective_user.id
        
        if user_id not in self.user_states or 'user_data' not in self.user_states[user_id]:
            await update.message.reply_text("❌ Сначала войдите в систему: /login")
            return
        
        user_data = self.user_states[user_id]['user_data']
        
        # Create new conversation
        conversation_id = self.db.create_user_conversation(user_data['id'])
        
        if conversation_id:
            # Update user state
            self.user_states[user_id]['current_conversation'] = conversation_id
            
            await update.message.reply_text(
                f"✅ Создан новый чат!\n\n"
                f"🆔 ID: {conversation_id[:8]}...\n"
                f"Теперь вы можете писать сообщения, и AI будет отвечать!"
            )
        else:
            await update.message.reply_text("❌ Ошибка при создании чата. Попробуйте позже.")
    
    async def logout_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /logout command."""
        user_id = update.effective_user.id
        
        if user_id in self.user_states:
            del self.user_states[user_id]
        
        await update.message.reply_text(
            "👋 Вы вышли из системы.\n\n"
            "Используйте /login для повторного входа или /register для регистрации."
        )
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command."""
        user_id = update.effective_user.id
        
        if user_id not in self.user_states or 'user_data' not in self.user_states[user_id]:
            await update.message.reply_text("❌ Сначала войдите в систему: /login")
            return
        
        user_data = self.user_states[user_id]['user_data']
        
        if not user_data['is_admin']:
            await update.message.reply_text("❌ У вас нет прав администратора.")
            return
        
        # Admin panel
        stats = self.db.get_conversation_stats()
        
        admin_text = f"""
👑 Админская панель

📊 Статистика системы:
💬 Всего чатов: {stats.get('total_conversations', 0)}
📝 Всего сообщений: {stats.get('total_messages', 0)}
👥 Всего пользователей: {stats.get('total_users', 0)}

🛠️ Доступные действия:
• Просмотр статистики
• Управление пользователями
• Мониторинг системы
        """
        
        await update.message.reply_text(admin_text)
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards."""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        if data.startswith("select_conv_"):
            conversation_id = data.replace("select_conv_", "")
            
            if user_id in self.user_states:
                self.user_states[user_id]['current_conversation'] = conversation_id
                
                await query.edit_message_text(
                    f"✅ Выбран чат: {conversation_id[:8]}...\n\n"
                    f"Теперь вы можете писать сообщения!"
                )
        
        elif data == "new_conversation":
            await self.new_chat_command(update, context)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular text messages."""
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Check if user is in registration/login flow
        if user_id in self.user_states and self.user_states[user_id].get('waiting_for'):
            await self.handle_auth_flow(update, context)
            return
        
        # Check if user is logged in
        if user_id not in self.user_states or 'user_data' not in self.user_states[user_id]:
            await update.message.reply_text(
                "❌ Сначала войдите в систему: /login\n"
                "Или зарегистрируйтесь: /register"
            )
            return
        
        user_data = self.user_states[user_id]['user_data']
        
        # Ensure user has a current conversation
        if not self.user_states[user_id].get('current_conversation'):
            conversation_id = self.db.create_user_conversation(user_data['id'])
            if conversation_id:
                self.user_states[user_id]['current_conversation'] = conversation_id
            else:
                await update.message.reply_text("❌ Ошибка при создании чата.")
                return
        
        conversation_id = self.user_states[user_id]['current_conversation']
        
        # Show typing indicator
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        try:
            # Get AI response
            response = self.ai_chatbot._llm_generate(message_text)
            
            # Save messages to database
            self.db.add_message(conversation_id, 'user', message_text)
            self.db.add_message(conversation_id, 'assistant', response)
            
            # Update conversation title if it's the first message
            messages = self.db.get_conversation_messages(conversation_id)
            if len(messages) == 2:  # First user message + AI response
                title = self.db.generate_conversation_title(conversation_id)
                self.db.update_conversation_title(conversation_id, title)
            
            # Send response
            await update.message.reply_text(response)
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при обработке сообщения. Попробуйте позже."
            )
    
    async def handle_auth_flow(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle authentication flow (registration/login)."""
        user_id = update.effective_user.id
        message_text = update.message.text
        state = self.user_states[user_id]
        
        if state['waiting_for'] == 'username':
            # Registration: username
            if len(message_text) < 3:
                await update.message.reply_text("❌ Имя пользователя должно содержать минимум 3 символа.")
                return
            
            state['temp_data']['username'] = message_text
            state['waiting_for'] = 'password'
            
            await update.message.reply_text(
                "🔐 Введите пароль (минимум 6 символов):"
            )
        
        elif state['waiting_for'] == 'password':
            # Registration: password
            if len(message_text) < 6:
                await update.message.reply_text("❌ Пароль должен содержать минимум 6 символов.")
                return
            
            state['temp_data']['password'] = message_text
            state['waiting_for'] = 'email'
            
            await update.message.reply_text(
                "📧 Введите email (или отправьте '-' чтобы пропустить):"
            )
        
        elif state['waiting_for'] == 'email':
            # Registration: email
            email = message_text if message_text != '-' else None
            
            # Create user
            user_id_db = self.db.create_user(
                username=state['temp_data']['username'],
                password=state['temp_data']['password'],
                email=email,
                telegram_id=user_id
            )
            
            if user_id_db:
                # Success
                user_data = self.db.get_user_by_telegram_id(user_id)
                self.user_states[user_id] = {
                    'user_data': user_data,
                    'current_conversation': None,
                    'waiting_for': None
                }
                
                await update.message.reply_text(
                    f"✅ Регистрация успешна!\n\n"
                    f"👤 Добро пожаловать, {user_data['username']}!\n"
                    f"Теперь ваши чаты будут синхронизированы с веб-версией.\n\n"
                    f"Используйте /newchat для создания чата или просто напишите сообщение!"
                )
            else:
                await update.message.reply_text(
                    "❌ Ошибка при регистрации. Возможно, имя пользователя уже занято."
                )
                # Reset state
                del self.user_states[user_id]
        
        elif state['waiting_for'] == 'login_username':
            # Login: username
            state['temp_data']['username'] = message_text
            state['waiting_for'] = 'login_password'
            
            await update.message.reply_text("🔐 Введите пароль:")
        
        elif state['waiting_for'] == 'login_password':
            # Login: password
            user_data = self.db.authenticate_user(
                state['temp_data']['username'],
                message_text
            )
            
            if user_data:
                # Link Telegram account if not already linked
                if not user_data['telegram_id']:
                    self.db.link_telegram_account(user_data['id'], user_id)
                    user_data['telegram_id'] = user_id
                
                # Success
                self.user_states[user_id] = {
                    'user_data': user_data,
                    'current_conversation': None,
                    'waiting_for': None
                }
                
                await update.message.reply_text(
                    f"✅ Вход выполнен успешно!\n\n"
                    f"👤 Добро пожаловать, {user_data['username']}!\n"
                    f"Ваши чаты синхронизированы с веб-версией.\n\n"
                    f"Используйте /conversations для просмотра чатов или /newchat для создания нового!"
                )
            else:
                await update.message.reply_text(
                    "❌ Неверное имя пользователя или пароль."
                )
                # Reset state
                del self.user_states[user_id]
    
    async def run(self):
        """Run the bot."""
        logger.info("Starting Telegram bot...")
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Telegram bot is running!")
        
        # Keep the bot running
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Stopping Telegram bot...")
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()

def main():
    """Main function to run the Telegram bot."""
    # Get configuration from environment variables
    token = os.getenv('TELEGRAM_BOT_TOKEN', '8214641027:AAFVumqKbhp0Mz7WdGpRLPYRQxM1wWA9mVo')
    llm_url = os.getenv('LLM_MODEL_URL', 'http://10.162.1.92:5000/v1/chat/completions')
    llm_model = os.getenv('LLM_MODEL_NAME', 'unsloth_Mistral-Small-3.2-24B-Instruct-2506-GGUF')
    api_key = os.getenv('LLM_API_KEY', '1234')
    
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable is required!")
        return
    
    # Create and run bot
    bot = TelegramChatbot(token, llm_url, llm_model, api_key)
    
    try:
        asyncio.run(bot.run())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")

if __name__ == '__main__':
    main()
