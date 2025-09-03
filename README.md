# AI Chatbot with Telegram Integration

A comprehensive AI chatbot system with web interface, Telegram bot integration, user authentication, and conversation synchronization.

## 🚀 Features

### Core Functionality
- **Local LLM Integration**: Connects to your local LLM endpoint
- **Dual Interface**: Web application + Telegram bot
- **User Authentication**: Secure login/registration system
- **Admin Panel**: User management and system administration
- **Chat Synchronization**: Conversations sync between web and Telegram

### Web Interface
- **Modern UI**: Responsive design with dark/light themes
- **Real-time Chat**: Instant message exchange with typing indicators
- **Multiple Responses**: Generate and compare multiple AI responses
- **Search Functionality**: Full-text search through conversation history
- **Avatar System**: 7 predefined avatars + custom upload
- **Settings Panel**: Customize bot persona, response style, and behavior

### Telegram Bot
- **User Registration**: Register and link Telegram accounts
- **Chat Management**: Create, switch, and manage conversations
- **Inline Keyboards**: Interactive conversation selection
- **Admin Commands**: Special commands for administrators
- **Account Linking**: Connect Telegram with web accounts

### User Management
- **Secure Authentication**: Password hashing with salt
- **Session Management**: Secure session handling
- **User Profiles**: Personal information and statistics
- **Admin Rights**: Special privileges for administrators

## 📋 Quick Start

### 1. Installation
```bash
# Clone or download the project
cd ai-chatbot

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration
```bash
# Copy environment template
cp env.example .env

# Edit .env with your settings
nano .env
```

Required environment variables:
```env
# LLM Configuration
LLM_URL=http://10.162.1.92:5000/v1/chat/completions
LLM_MODEL_NAME=unsloth_Mistral-Small-3.2-24B-Instruct-2506-GGUF
LLM_API_KEY=1234

# Telegram Bot (get from @BotFather)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Flask Security
FLASK_SECRET_KEY=your-secret-key-change-this-in-production
```

### 3. Create Admin User
```bash
python create_admin.py
```

### 4. Run the System

#### Web Application
```bash
python app.py
```
Open: `http://localhost:5000`

#### Telegram Bot
```bash
python telegram_bot.py
```

## 🔧 Setup Instructions

### Telegram Bot Setup
1. **Create Bot**:
   - Message @BotFather on Telegram
   - Use `/newbot` command
   - Follow instructions to get your bot token

2. **Configure Bot**:
   - Add token to `.env` file
   - Set bot commands (optional):
     ```
     start - Start the bot
     help - Show help
     login - Login to account
     register - Register new account
     profile - View profile
     conversations - List conversations
     newchat - Create new chat
     logout - Logout
     admin - Admin panel
     ```

### Database Setup
The system automatically creates the database on first run:
- **Users**: Authentication and profile data
- **Sessions**: User session management
- **Conversations**: Chat sessions with metadata
- **Messages**: Individual messages with timestamps

### User Registration Flow
1. **Web**: Users register at `/register`
2. **Telegram**: Users use `/register` command
3. **Account Linking**: Telegram accounts can be linked to web accounts
4. **Synchronization**: All conversations sync between platforms

## 📱 Usage

### Web Interface
1. **Login**: Use your credentials at `/login`
2. **Chat**: Start conversations in the main interface
3. **Settings**: Customize bot behavior and appearance
4. **Search**: Find conversations using the search bar
5. **Admin**: Access admin panel if you have admin rights

### Telegram Bot
1. **Start**: Send `/start` to begin
2. **Register/Login**: Use `/register` or `/login`
3. **Chat**: Send messages to start conversations
4. **Manage**: Use `/conversations` to switch between chats
5. **New Chat**: Use `/newchat` to create new conversations

### Admin Functions
- **User Management**: View and manage user accounts
- **System Statistics**: Monitor usage and performance
- **Database Management**: Access to all system data

## 🏗️ Project Structure

```
ai-chatbot/
├── ai_chatbot.py          # Core chatbot logic
├── app.py                 # Flask web application
├── telegram_bot.py        # Telegram bot implementation
├── database.py            # Database operations
├── create_admin.py        # Admin user creation script
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── env.example            # Environment variables template
├── templates/             # HTML templates
│   ├── index.html         # Main chat interface
│   ├── login.html         # Login page
│   └── register.html      # Registration page
├── static/                # Static assets
│   ├── css/
│   │   ├── style.css      # Main styles
│   │   └── auth.css       # Authentication styles
│   └── js/
│       └── app.js         # Frontend JavaScript
└── README.md
```

## 🔐 Security Features

- **Password Hashing**: SHA-256 with salt
- **Session Management**: Secure session tokens with expiration
- **Input Validation**: All user inputs are validated
- **SQL Injection Protection**: Parameterized queries
- **CSRF Protection**: Flask session-based protection

## 🎨 Customization

### Bot Personas
Choose from predefined personalities:
- **Аня**: Поддерживающая собеседница
- **Алина**: Креативный помощник
- **Андрей**: Технический эксперт
- **Алекс**: Дружелюбный наставник
- **Мария**: Аналитический консультант
- **Дмитрий**: Юмористический собеседник

### Response Style
Adjust bot behavior:
- **Empathy**: Level of emotional support
- **Wit**: Humor and cleverness
- **Directness**: Straightforward communication
- **Coaching**: Guidance and advice
- **Creativity**: Original and creative responses

### Avatars
- 7 predefined colorful avatars
- Custom avatar upload
- Automatic avatar selection based on persona

## 🚨 Troubleshooting

### Common Issues

1. **Telegram Bot Not Responding**:
   - Check bot token in `.env`
   - Ensure bot is running: `python telegram_bot.py`
   - Verify internet connection

2. **Web App Login Issues**:
   - Check database exists: `chatbot.db`
   - Create admin user: `python create_admin.py`
   - Verify session configuration

3. **LLM Connection Errors**:
   - Check LLM endpoint URL
   - Verify API key
   - Test LLM server connectivity

4. **Database Errors**:
   - Delete `chatbot.db` to reset
   - Check file permissions
   - Verify SQLite installation

### Logs and Debugging
- **Web App**: Check console output for Flask logs
- **Telegram Bot**: Monitor terminal for bot logs
- **Database**: SQLite logs in application output

## 🔄 API Endpoints

### Authentication
- `POST /login` - User login
- `POST /register` - User registration
- `GET /logout` - User logout

### Chat Management
- `GET /conversations` - List user conversations
- `POST /chat` - Send message
- `POST /chat/multiple` - Generate multiple responses
- `GET /search` - Search conversations

### Admin
- `GET /admin` - Admin panel (admin only)
- `GET /admin/users` - User management (admin only)

## 📈 Future Enhancements

- **Multi-language Support**: Internationalization
- **Voice Messages**: Audio input/output
- **File Sharing**: Document and image support
- **Group Chats**: Multi-user conversations
- **Analytics Dashboard**: Usage statistics
- **API Integration**: Third-party service connections

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review logs for error messages
3. Create an issue with detailed information
4. Contact the administrator