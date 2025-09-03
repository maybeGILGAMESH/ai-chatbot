#!/usr/bin/env python3
"""
Flask Web Application for AI Chatbot

This module provides a web interface for the AI chatbot,
allowing users to interact with the chatbot through a browser.
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import json
import uuid
from datetime import datetime
from functools import wraps
from ai_chatbot import AIChatbot
from config import default_config
from database import db

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Store chatbot instances per session
chatbots = {}

def login_required(f):
    """Decorator to require login for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin privileges for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        
        user = db.validate_session(session.get('session_id'))
        if not user or not user.get('is_admin'):
            return jsonify({'error': 'Admin privileges required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def generate_smart_title(message):
    """Generate a smart title for conversation based on the first message."""
    try:
        # Get chatbot instance for title generation
        bot = get_chatbot()
        
        # Create a prompt for title generation
        title_prompt = f"""
Проанализируй следующее сообщение пользователя и создай краткое, информативное название для диалога.

Сообщение: "{message}"

Требования к названию:
- Максимум 50 символов
- Отражает основную тему или вопрос
- На русском языке
- Без кавычек и лишних символов
- Если это вопрос, включи ключевые слова
- Если это просьба о помощи, укажи область помощи

Примеры хороших названий:
- "Вопрос о Python программировании"
- "Помощь с настройкой сервера"
- "Обсуждение дизайна интерфейса"
- "Планирование проекта"

Название:"""
        
        # Generate title using the chatbot
        title = bot._llm_generate(title_prompt)
        
        # Clean up the title
        title = title.strip()
        if title.startswith('"') and title.endswith('"'):
            title = title[1:-1]
        
        # Limit length
        if len(title) > 50:
            title = title[:47] + "..."
        
        # Fallback if title is too short or empty
        if len(title) < 3:
            title = message[:47] + "..." if len(message) > 50 else message
        
        return title
        
    except Exception as e:
        # Fallback to simple title generation
        title = message.strip()
        if len(title) > 50:
            title = title[:47] + "..."
        return title or "Новый диалог"

def get_chatbot():
    """Get or create a chatbot instance for the current session."""
    session_id = session.get('session_id')
    if not session_id:
        session_id = str(uuid.uuid4())
        session['session_id'] = session_id
    
    if session_id not in chatbots:
        chatbots[session_id] = AIChatbot(
            model_url=default_config.model.url,
            model_name=default_config.model.name,
            api_key=default_config.model.api_key,
            max_history=default_config.chat.max_history
        )
        # Set system prompt
        chatbots[session_id].set_system_prompt(default_config.chat.system_prompt)
    
    return chatbots[session_id]

def get_or_create_conversation():
    """Get or create a conversation for the current session."""
    conversation_id = session.get('conversation_id')
    if not conversation_id:
        user_id = session.get('user_id')
        if user_id:
            conversation_id = db.create_user_conversation(user_id)
        else:
            conversation_id = db.create_conversation()
        session['conversation_id'] = conversation_id
    return conversation_id

@app.route('/')
def index():
    """Main page with chat interface."""
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        user = db.authenticate_user(username, password)
        if user:
            # Create session
            session_id = db.create_session(user['id'])
            if session_id:
                session['user_id'] = user['id']
                session['session_id'] = session_id
                session['username'] = user['username']
                session['is_admin'] = user['is_admin']
                
                return jsonify({
                    'success': True,
                    'message': 'Login successful',
                    'user': {
                        'id': user['id'],
                        'username': user['username'],
                        'is_admin': user['is_admin']
                    }
                })
        
        return jsonify({'error': 'Invalid username or password'}), 401
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration."""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        if len(username) < 3:
            return jsonify({'error': 'Username must be at least 3 characters long'}), 400
        
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters long'}), 400
        
        user_id = db.create_user(username, password, email)
        if user_id:
            return jsonify({
                'success': True,
                'message': 'Registration successful. Please log in.'
            })
        else:
            return jsonify({'error': 'Username already exists'}), 400
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Handle user logout."""
    if 'session_id' in session:
        db.delete_session(session['session_id'])
    
    session.clear()
    return redirect(url_for('login'))

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    """Handle chat messages."""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get chatbot and conversation
        bot = get_chatbot()
        conversation_id = get_or_create_conversation()
        
        # Save user message to database
        db.add_message(conversation_id, 'user', message)
        
        # Get response from chatbot
        response = bot.chat(message, use_history=default_config.chat.use_history)
        
        # Save bot response to database
        db.add_message(conversation_id, 'assistant', response)
        
        # Generate conversation title if this is the first exchange
        messages = db.get_conversation_messages(conversation_id)
        if len(messages) == 2:  # First user + bot message
            title = generate_smart_title(message)
            db.update_conversation_title(conversation_id, title)
        
        # Get conversation history
        history = bot.get_history()
        
        return jsonify({
            'response': response,
            'history': history,
            'conversation_id': conversation_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat/multiple', methods=['POST'])
@login_required
def chat_multiple():
    """Handle multiple response generation."""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        count = data.get('count', 2)
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get chatbot and conversation
        bot = get_chatbot()
        conversation_id = get_or_create_conversation()
        
        # Save user message to database
        db.add_message(conversation_id, 'user', message)
        
        # Generate multiple responses
        responses = []
        for i in range(count):
            response = bot.chat(message, use_history=default_config.chat.use_history)
            responses.append(response)
        
        # Save first response to database (as primary)
        if responses:
            db.add_message(conversation_id, 'assistant', responses[0], 
                          metadata={'multiple_responses': responses})
        
        # Generate conversation title if this is the first exchange
        messages = db.get_conversation_messages(conversation_id)
        if len(messages) == 2:  # First user + bot message
            title = generate_smart_title(message)
            db.update_conversation_title(conversation_id, title)
        
        return jsonify({
            'responses': responses,
            'conversation_id': conversation_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat/select', methods=['POST'])
@login_required
def select_response():
    """Update conversation with selected response."""
    try:
        data = request.get_json()
        response = data.get('response', '').strip()
        conversation_id = data.get('conversation_id')
        
        if not response or not conversation_id:
            return jsonify({'error': 'Response and conversation_id are required'}), 400
        
        # Update the last assistant message with the selected response
        # This is a simplified approach - in a real app you might want to track which response was selected
        db.update_conversation_title(conversation_id, f"Selected response: {response[:30]}...")
        
        return jsonify({'success': True, 'message': 'Response updated'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/clear', methods=['POST'])
@login_required
def clear_chat():
    """Clear chat history."""
    try:
        bot = get_chatbot()
        bot.clear_history()
        
        # Create new conversation for user
        user_id = session['user_id']
        conversation_id = db.create_user_conversation(user_id)
        session['conversation_id'] = conversation_id
        
        return jsonify({'success': True, 'message': 'Chat history cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/conversations', methods=['GET'])
@login_required
def get_conversations():
    """Get user's conversations."""
    try:
        user_id = session['user_id']
        conversations = db.get_user_conversations(user_id)
        return jsonify({'conversations': conversations})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/conversations/<conversation_id>', methods=['GET'])
def get_conversation(conversation_id):
    """Get specific conversation."""
    try:
        messages = db.get_conversation_messages(conversation_id)
        return jsonify({'messages': messages})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/conversations/<conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id):
    """Delete a conversation."""
    try:
        db.delete_conversation(conversation_id)
        return jsonify({'success': True, 'message': 'Conversation deleted'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/conversations/<conversation_id>/title', methods=['PUT'])
def update_conversation_title(conversation_id):
    """Update conversation title."""
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        
        if not title:
            return jsonify({'error': 'Title cannot be empty'}), 400
        
        db.update_conversation_title(conversation_id, title)
        return jsonify({'success': True, 'message': 'Title updated'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search', methods=['GET'])
def search_conversations():
    """Search conversations by content."""
    try:
        query = request.args.get('q', '').strip()
        
        if not query:
            return jsonify({'error': 'Search query cannot be empty'}), 400
        
        conversations = db.search_conversations(query)
        return jsonify({'conversations': conversations, 'query': query})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/info')
def get_info():
    """Get chatbot information."""
    try:
        bot = get_chatbot()
        info = bot.get_model_info()
        return jsonify(info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_history():
    """Get chat history."""
    try:
        bot = get_chatbot()
        history = bot.get_history()
        return jsonify({'history': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/config', methods=['GET', 'POST'])
def config():
    """Get or update configuration."""
    if request.method == 'GET':
        return jsonify(default_config.to_dict())
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Update configuration (simplified version)
            if 'system_prompt' in data:
                bot = get_chatbot()
                bot.set_system_prompt(data['system_prompt'])
            
            return jsonify({'success': True, 'message': 'Configuration updated'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🤖 AI Chatbot Web Interface")
    print("=" * 50)
    print(f"Model: {default_config.model.name}")
    print(f"Endpoint: {default_config.model.url}")
    print("=" * 50)
    print("Starting web server...")
    print("Open your browser and go to: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
