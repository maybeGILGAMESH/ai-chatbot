// AI Chatbot Web Interface JavaScript

class ChatbotApp {
    constructor() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.infoBtn = document.getElementById('infoBtn');
        this.settingsBtn = document.getElementById('settingsBtn');
        this.logoutBtn = document.getElementById('logoutBtn');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.infoModal = document.getElementById('infoModal');
        this.settingsModal = document.getElementById('settingsModal');
        this.errorToast = document.getElementById('errorToast');
        this.successToast = document.getElementById('successToast');
        this.botName = document.getElementById('botName');
        this.sidebar = document.getElementById('sidebar');
        this.sidebarToggle = document.getElementById('sidebarToggle');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.conversationsList = document.getElementById('conversationsList');
        this.searchInput = document.getElementById('searchInput');
        this.clearSearchBtn = document.getElementById('clearSearchBtn');
        
        this.isTyping = false;
        this.settings = this.loadSettings();
        this.currentConversationId = null;
        this.searchQuery = '';
        this.isSearching = false;
        this.currentAvatar = null;
        this.predefinedAvatars = this.getPredefinedAvatars();
        this.init();
    }
    
    getPredefinedAvatars() {
        return [
            {
                id: 'default',
                name: 'Default Bot',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM2NjdlZWEiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            },
            {
                id: 'anya',
                name: 'Аня',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiNlOTYzYzMiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            },
            {
                id: 'alina',
                name: 'Алина',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM5YzI3YjAiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            },
            {
                id: 'andrey',
                name: 'Андрей',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiMzMzc5ZGIiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            },
            {
                id: 'alex',
                name: 'Алекс',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiNmNTkzMDAiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            },
            {
                id: 'maria',
                name: 'Мария',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM4ZTQ0YjMiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            },
            {
                id: 'dmitry',
                name: 'Дмитрий',
                svg: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM0Y2FmNTAiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'
            }
        ];
    }
    
    init() {
        this.setupEventListeners();
        this.setWelcomeTime();
        this.autoResizeTextarea();
        this.loadSettingsToUI();
        this.updateSystemPrompt();
        this.observeNewMessages();
        this.loadConversations();
        this.initializeAvatars();
    }
    
    setupEventListeners() {
        // Send message
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Input validation
        this.messageInput.addEventListener('input', () => {
            this.updateCharCount();
            this.updateSendButton();
            this.autoResizeTextarea();
            this.showTypingIndicator();
        });
        
        // Clear chat
        this.clearBtn.addEventListener('click', () => this.clearChat());
        
        // Show info
        this.infoBtn.addEventListener('click', () => this.showInfo());
        
        // Show settings
        this.settingsBtn.addEventListener('click', () => this.showSettings());
        
        // Logout
        this.logoutBtn.addEventListener('click', () => this.logout());
        
        // Modal close
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const modal = e.target.closest('.modal');
                if (modal) {
                    modal.style.display = 'none';
                }
            });
        });
        
        // Close modals when clicking outside
        this.infoModal.addEventListener('click', (e) => {
            if (e.target === this.infoModal) {
                this.hideInfo();
            }
        });
        
        this.settingsModal.addEventListener('click', (e) => {
            if (e.target === this.settingsModal) {
                this.hideSettings();
            }
        });
        
        // Settings event listeners
        this.setupSettingsListeners();
        
        // Sidebar event listeners
        this.sidebarToggle.addEventListener('click', () => this.toggleSidebar());
        this.newChatBtn.addEventListener('click', () => this.createNewChat());
        
        // Search event listeners
        this.searchInput.addEventListener('input', (e) => this.handleSearch(e.target.value));
        this.clearSearchBtn.addEventListener('click', () => this.clearSearch());
        
        // Avatar event listeners
        document.getElementById('avatarUpload').addEventListener('change', (e) => this.handleAvatarUpload(e));
        
        // Toast close
        document.querySelectorAll('.toast-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.target.closest('.toast').style.display = 'none';
            });
        });
        
        // Auto-hide toasts
        this.setupToastAutoHide();
    }
    
    setWelcomeTime() {
        const welcomeTime = document.getElementById('welcomeTime');
        if (welcomeTime) {
            welcomeTime.textContent = this.formatTime(new Date());
        }
    }
    
    updateCharCount() {
        const charCount = document.querySelector('.char-count');
        const length = this.messageInput.value.length;
        charCount.textContent = `${length}/2000`;
        
        if (length > 1800) {
            charCount.style.color = '#f44336';
        } else if (length > 1500) {
            charCount.style.color = '#ff9800';
        } else {
            charCount.style.color = '#666';
        }
    }
    
    updateSendButton() {
        const hasText = this.messageInput.value.trim().length > 0;
        this.sendBtn.disabled = !hasText || this.isTyping;
    }
    
    autoResizeTextarea() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || this.isTyping) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Clear input
        this.messageInput.value = '';
        this.updateCharCount();
        this.updateSendButton();
        this.autoResizeTextarea();
        
        // Show typing indicator
        this.showTyping();
        
        try {
            // Always generate single response for now
            await this.generateSingleResponse(message);
            
        } catch (error) {
            console.error('Error sending message:', error);
            this.hideTyping();
            this.showError('Failed to send message: ' + error.message);
        }
    }
    
    async generateSingleResponse(message) {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to send message');
        }
        
        // Hide typing indicator
        this.hideTyping();
        
        // Add bot response
        this.addMessage(data.response, 'bot');
        
        // Update current conversation ID
        if (data.conversation_id) {
            this.currentConversationId = data.conversation_id;
            this.updateActiveConversation();
        }
        
        // Reload conversations to show updated titles (only if not searching)
        if (!this.isSearching) {
            await this.loadConversations();
        }
    }
    
    async generateMultipleResponses(message, count) {
        console.log('Sending request to /chat/multiple with:', { message, count });
        
        const response = await fetch('/chat/multiple', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message, count })
        });
        
        const data = await response.json();
        console.log('Response from /chat/multiple:', data);
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to generate responses');
        }
        
        // Hide typing indicator
        this.hideTyping();
        
        // Add multiple response options
        console.log('Adding multiple responses:', data.responses);
        this.addMultipleResponses(data.responses);
        
        // Update current conversation ID
        if (data.conversation_id) {
            this.currentConversationId = data.conversation_id;
            this.updateActiveConversation();
        }
        
        // Reload conversations to show updated titles (only if not searching)
        if (!this.isSearching) {
            await this.loadConversations();
        }
    }
    
    addMultipleResponses(responses) {
        const container = document.createElement('div');
        container.className = 'multiple-responses';
        container.dataset.responses = JSON.stringify(responses);
        
        responses.forEach((response, index) => {
            const responseDiv = document.createElement('div');
            responseDiv.className = 'response-option';
            responseDiv.innerHTML = `
                <div class="response-header">
                    <span class="response-number">Вариант ${index + 1}</span>
                    <div class="response-actions">
                        <button class="btn-tiny btn-select" onclick="app.selectResponse(${index})" title="Выбрать этот ответ">
                            <i class="fas fa-check"></i>
                        </button>
                        <button class="btn-tiny btn-copy" onclick="app.copyResponse('${response.replace(/'/g, "\\'")}')" title="Копировать">
                            <i class="fas fa-copy"></i>
                        </button>
                    </div>
                </div>
                <div class="response-content">
                    ${this.formatMessage(response)}
                </div>
            `;
            container.appendChild(responseDiv);
        });
        
        this.chatMessages.appendChild(container);
        this.scrollToBottom();
    }
    
    showTypingIndicator() {
        // Show typing indicator when user is typing
        if (this.messageInput.value.length > 0) {
            // Could add a visual indicator here
        }
    }
    
    selectResponse(index) {
        // Find the multiple responses container
        const container = document.querySelector('.multiple-responses');
        if (!container) return;
        
        try {
            const responses = JSON.parse(container.dataset.responses);
            const selectedResponse = responses[index];
            
            if (!selectedResponse) return;
            
            // Replace the multiple responses with the selected one
            const botMessage = document.createElement('div');
            botMessage.className = 'message bot-message';
            botMessage.innerHTML = `
                <div class="message-avatar">
                    <img src="${this.currentAvatar ? this.currentAvatar.svg : 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM2NjdlZWEiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+'}" alt="Bot Avatar" class="bot-avatar-img">
                </div>
                <div class="message-content">
                    <div class="message-text">
                        ${this.formatMessage(selectedResponse)}
                    </div>
                    <div class="message-time">${new Date().toLocaleTimeString()}</div>
                </div>
            `;
            
            // Replace the container with the selected response
            container.replaceWith(botMessage);
            
            // Update the conversation in the database
            this.updateSelectedResponse(selectedResponse);
            
            this.showSuccess(`Выбран вариант ${index + 1}`);
            this.scrollToBottom();
            
        } catch (error) {
            console.error('Error selecting response:', error);
            this.showError('Ошибка при выборе ответа');
        }
    }
    
    async updateSelectedResponse(response) {
        try {
            // Send the selected response to the server to update the conversation
            const response_data = await fetch('/chat/select', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    response: response,
                    conversation_id: this.currentConversationId
                })
            });
            
            if (!response_data.ok) {
                console.error('Failed to update selected response');
            }
        } catch (error) {
            console.error('Error updating selected response:', error);
        }
    }
    
    copyResponse(text) {
        navigator.clipboard.writeText(text).then(() => {
            this.showSuccess('Ответ скопирован в буфер обмена!');
        }).catch(err => {
            console.error('Failed to copy text: ', err);
            this.showError('Не удалось скопировать текст');
        });
    }
    
    addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        
        if (sender === 'user') {
            avatar.innerHTML = '<i class="fas fa-user"></i>';
        } else {
            const avatarImg = document.createElement('img');
            avatarImg.className = 'bot-avatar-img';
            avatarImg.src = this.currentAvatar ? this.currentAvatar.svg : 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM2NjdlZWEiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+';
            avatarImg.alt = 'Bot Avatar';
            avatar.appendChild(avatarImg);
        }
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const messageText = document.createElement('div');
        messageText.className = 'message-text';
        messageText.textContent = text;
        
        const messageTime = document.createElement('div');
        messageTime.className = 'message-time';
        messageTime.textContent = this.formatTime(new Date());
        
        content.appendChild(messageText);
        content.appendChild(messageTime);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    showTyping() {
        this.isTyping = true;
        this.typingIndicator.style.display = 'block';
        this.updateSendButton();
        this.scrollToBottom();
    }
    
    hideTyping() {
        this.isTyping = false;
        this.typingIndicator.style.display = 'none';
        this.updateSendButton();
    }
    
    async clearChat() {
        if (!confirm('Are you sure you want to clear the chat history?')) {
            return;
        }
        
        try {
            const response = await fetch('/clear', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to clear chat');
            }
            
            // Clear chat messages (keep welcome message)
            const messages = this.chatMessages.querySelectorAll('.message:not(:first-child)');
            messages.forEach(msg => msg.remove());
            
            this.showSuccess('Chat history cleared successfully');
            
        } catch (error) {
            console.error('Error clearing chat:', error);
            this.showError('Failed to clear chat: ' + error.message);
        }
    }
    
    async showInfo() {
        this.infoModal.style.display = 'block';
        
        const modelInfo = document.getElementById('modelInfo');
        modelInfo.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Loading...</div>';
        
        try {
            const response = await fetch('/info');
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to load model info');
            }
            
            modelInfo.innerHTML = this.formatModelInfo(data);
            
        } catch (error) {
            console.error('Error loading model info:', error);
            modelInfo.innerHTML = `<div class="error">Failed to load model info: ${error.message}</div>`;
        }
    }
    
    hideInfo() {
        this.infoModal.style.display = 'none';
    }
    
    setupSettingsListeners() {
        // Persona selection
        document.getElementById('personaSelect').addEventListener('change', (e) => {
            const customGroup = document.getElementById('customPersonaGroup');
            if (e.target.value === 'custom') {
                customGroup.style.display = 'block';
            } else {
                customGroup.style.display = 'none';
            }
        });
        
        // Slider updates
        const sliders = ['empathySlider', 'witSlider', 'directSlider', 'coachSlider', 'temperatureSlider'];
        sliders.forEach(sliderId => {
            const slider = document.getElementById(sliderId);
            const valueSpan = document.getElementById(sliderId.replace('Slider', 'Value'));
            
            slider.addEventListener('input', (e) => {
                valueSpan.textContent = e.target.value;
            });
        });
        
        // Save settings
        document.getElementById('saveSettings').addEventListener('click', () => this.saveSettings());
        
        // Reset settings
        document.getElementById('resetSettings').addEventListener('click', () => this.resetSettings());
    }
    
    loadSettings() {
        const defaultSettings = {
            botName: 'AI Assistant',
            persona: 'Аня — поддерживающая собеседница',
            customPersona: '',
            empathy: 0.8,
            wit: 0.3,
            direct: 0.5,
            coach: 0.6,
            temperature: 0.4,
            responseCount: 4
        };
        
        const saved = localStorage.getItem('chatbotSettings');
        return saved ? { ...defaultSettings, ...JSON.parse(saved) } : defaultSettings;
    }
    
    saveSettings() {
        const settings = {
            botName: document.getElementById('botNameInput').value,
            persona: document.getElementById('personaSelect').value,
            customPersona: document.getElementById('customPersona').value,
            empathy: parseFloat(document.getElementById('empathySlider').value),
            wit: parseFloat(document.getElementById('witSlider').value),
            direct: parseFloat(document.getElementById('directSlider').value),
            coach: parseFloat(document.getElementById('coachSlider').value),
            temperature: parseFloat(document.getElementById('temperatureSlider').value),
            responseCount: parseInt(document.getElementById('responseCount').value)
        };
        
        this.settings = settings;
        localStorage.setItem('chatbotSettings', JSON.stringify(settings));
        
        // Update bot name in header
        this.botName.textContent = settings.botName;
        
        // Update system prompt
        this.updateSystemPrompt();
        
        this.hideSettings();
        this.showSuccess('Settings saved successfully!');
    }
    
    resetSettings() {
        if (confirm('Are you sure you want to reset all settings to default?')) {
            localStorage.removeItem('chatbotSettings');
            this.settings = this.loadSettings();
            this.loadSettingsToUI();
            this.showSuccess('Settings reset to default!');
        }
    }
    
    loadSettingsToUI() {
        document.getElementById('botNameInput').value = this.settings.botName;
        document.getElementById('personaSelect').value = this.settings.persona;
        document.getElementById('customPersona').value = this.settings.customPersona;
        document.getElementById('empathySlider').value = this.settings.empathy;
        document.getElementById('empathyValue').textContent = this.settings.empathy;
        document.getElementById('witSlider').value = this.settings.wit;
        document.getElementById('witValue').textContent = this.settings.wit;
        document.getElementById('directSlider').value = this.settings.direct;
        document.getElementById('directValue').textContent = this.settings.direct;
        document.getElementById('coachSlider').value = this.settings.coach;
        document.getElementById('coachValue').textContent = this.settings.coach;
        document.getElementById('temperatureSlider').value = this.settings.temperature;
        document.getElementById('temperatureValue').textContent = this.settings.temperature;
        document.getElementById('responseCount').value = this.settings.responseCount;
        
        // Update bot name in header
        this.botName.textContent = this.settings.botName;
        
        // Show/hide custom persona
        const customGroup = document.getElementById('customPersonaGroup');
        if (this.settings.persona === 'custom') {
            customGroup.style.display = 'block';
        } else {
            customGroup.style.display = 'none';
        }
    }
    
    updateSystemPrompt() {
        let persona = this.settings.persona;
        if (persona === 'custom' && this.settings.customPersona) {
            persona = this.settings.customPersona;
        }
        
        const systemPrompt = `You are ${this.settings.botName}. ${persona}. 
        
        Response style guidelines:
        - Empathy level: ${this.settings.empathy} (0=neutral, 1=very empathetic)
        - Humor level: ${this.settings.wit} (0=serious, 1=very humorous)
        - Directness: ${this.settings.direct} (0=subtle, 1=very direct)
        - Coaching style: ${this.settings.coach} (0=informational, 1=very guiding)
        - Creativity: ${this.settings.temperature} (0=conservative, 1=very creative)
        
        Adapt your responses according to these parameters while maintaining your core personality.`;
        
        // Send system prompt update to server
        fetch('/config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ system_prompt: systemPrompt })
        }).catch(error => {
            console.error('Error updating system prompt:', error);
        });
    }
    
    showSettings() {
        this.loadSettingsToUI();
        this.settingsModal.style.display = 'block';
    }
    
    hideSettings() {
        this.settingsModal.style.display = 'none';
    }
    
    logout() {
        if (confirm('Вы уверены, что хотите выйти из аккаунта?')) {
            // Redirect to logout endpoint
            window.location.href = '/logout';
        }
    }
    
    // Sidebar and conversation management
    toggleSidebar() {
        this.sidebar.classList.toggle('open');
    }
    
    async loadConversations() {
        // Don't load if we're currently searching
        if (this.isSearching) return;
        
        try {
            const response = await fetch('/conversations');
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to load conversations');
            }
            
            this.renderConversations(data.conversations);
        } catch (error) {
            console.error('Error loading conversations:', error);
            this.conversationsList.innerHTML = '<div class="error">Failed to load conversations</div>';
        }
    }
    
    renderConversations(conversations) {
        if (conversations.length === 0) {
            this.conversationsList.innerHTML = '<div class="no-conversations">No conversations yet. Start a new chat!</div>';
            return;
        }
        
        this.conversationsList.innerHTML = conversations.map(conv => `
            <div class="conversation-item ${conv.id === this.currentConversationId ? 'active' : ''}" 
                 data-conversation-id="${conv.id}">
                <div class="conversation-title">${conv.title || 'Untitled Conversation'}</div>
                <div class="conversation-meta">
                    <span>${new Date(conv.updated_at).toLocaleDateString()}</span>
                    <span>${conv.message_count} messages</span>
                </div>
                <div class="conversation-actions">
                    <button class="btn-tiny btn-edit" onclick="event.stopPropagation(); app.editConversationTitle('${conv.id}')">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-tiny btn-delete" onclick="event.stopPropagation(); app.deleteConversation('${conv.id}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `).join('');
        
        // Add click listeners
        this.conversationsList.querySelectorAll('.conversation-item').forEach(item => {
            item.addEventListener('click', () => {
                const conversationId = item.dataset.conversationId;
                this.loadConversation(conversationId);
            });
        });
    }
    
    async loadConversation(conversationId) {
        try {
            const response = await fetch(`/conversations/${conversationId}`);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to load conversation');
            }
            
            // Clear current chat
            this.chatMessages.innerHTML = '';
            
            // Load messages
            data.messages.forEach(msg => {
                this.addMessage(msg.content, msg.role);
            });
            
            // Update active conversation
            this.currentConversationId = conversationId;
            this.updateActiveConversation();
            
            // Close sidebar on mobile
            if (window.innerWidth <= 768) {
                this.sidebar.classList.remove('open');
            }
            
        } catch (error) {
            console.error('Error loading conversation:', error);
            this.showError('Failed to load conversation: ' + error.message);
        }
    }
    
    async createNewChat() {
        try {
            // Clear current chat
            this.chatMessages.innerHTML = `
                <div class="message bot-message">
                    <div class="message-avatar">
                        <i class="fas fa-robot"></i>
                    </div>
                    <div class="message-content">
                        <div class="message-text">
                            Hello! I'm your AI assistant. How can I help you today?
                        </div>
                        <div class="message-time" id="welcomeTime"></div>
                    </div>
                </div>
            `;
            this.setWelcomeTime();
            
            // Create new conversation
            const response = await fetch('/clear', { method: 'POST' });
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to create new chat');
            }
            
            // Reload conversations (only if not searching)
            if (!this.isSearching) {
                await this.loadConversations();
            }
            
            // Close sidebar on mobile
            if (window.innerWidth <= 768) {
                this.sidebar.classList.remove('open');
            }
            
        } catch (error) {
            console.error('Error creating new chat:', error);
            this.showError('Failed to create new chat: ' + error.message);
        }
    }
    
    async deleteConversation(conversationId) {
        if (!confirm('Are you sure you want to delete this conversation?')) {
            return;
        }
        
        try {
            const response = await fetch(`/conversations/${conversationId}`, {
                method: 'DELETE'
            });
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to delete conversation');
            }
            
            // If this was the current conversation, create a new one
            if (conversationId === this.currentConversationId) {
                await this.createNewChat();
            } else {
                await this.loadConversations();
            }
            
            this.showSuccess('Conversation deleted successfully');
            
        } catch (error) {
            console.error('Error deleting conversation:', error);
            this.showError('Failed to delete conversation: ' + error.message);
        }
    }
    
    async editConversationTitle(conversationId) {
        const newTitle = prompt('Enter new title:');
        if (!newTitle || newTitle.trim() === '') return;
        
        try {
            const response = await fetch(`/conversations/${conversationId}/title`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ title: newTitle.trim() })
            });
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Failed to update title');
            }
            
            if (!this.isSearching) {
                await this.loadConversations();
            }
            this.showSuccess('Title updated successfully');
            
        } catch (error) {
            console.error('Error updating title:', error);
            this.showError('Failed to update title: ' + error.message);
        }
    }
    
    updateActiveConversation() {
        // Update active state in sidebar
        this.conversationsList.querySelectorAll('.conversation-item').forEach(item => {
            item.classList.toggle('active', item.dataset.conversationId === this.currentConversationId);
        });
    }
    
    // Search functionality
    async handleSearch(query) {
        this.searchQuery = query.trim();
        
        // Show/hide clear button
        this.clearSearchBtn.style.display = this.searchQuery ? 'block' : 'none';
        
        if (this.searchQuery.length === 0) {
            // Load all conversations
            this.isSearching = false;
            await this.loadConversations();
        } else if (this.searchQuery.length >= 2) {
            // Perform search
            this.isSearching = true;
            await this.performSearch(this.searchQuery);
        }
    }
    
    async performSearch(query) {
        try {
            const response = await fetch(`/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Search failed');
            }
            
            this.renderSearchResults(data.conversations, query);
            
        } catch (error) {
            console.error('Search error:', error);
            this.conversationsList.innerHTML = '<div class="error">Search failed. Please try again.</div>';
        }
    }
    
    renderSearchResults(conversations, query) {
        if (conversations.length === 0) {
            this.conversationsList.innerHTML = `
                <div class="search-results-info">
                    No conversations found for "${query}"
                </div>
                <div class="no-results">
                    <i class="fas fa-search"></i><br>
                    Try different keywords or check your spelling.
                </div>
            `;
            return;
        }
        
        // Add search results info
        const resultsInfo = document.createElement('div');
        resultsInfo.className = 'search-results-info';
        resultsInfo.innerHTML = `Found ${conversations.length} conversation${conversations.length !== 1 ? 's' : ''} for "${query}"`;
        
        // Render conversations with highlighting
        const conversationsHtml = conversations.map(conv => `
            <div class="conversation-item ${conv.id === this.currentConversationId ? 'active' : ''}" 
                 data-conversation-id="${conv.id}">
                <div class="conversation-title">${this.highlightText(conv.title || 'Untitled Conversation', query)}</div>
                <div class="conversation-meta">
                    <span>${new Date(conv.updated_at).toLocaleDateString()}</span>
                    <span>${conv.message_count} messages</span>
                </div>
                <div class="conversation-actions">
                    <button class="btn-tiny btn-edit" onclick="event.stopPropagation(); app.editConversationTitle('${conv.id}')">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn-tiny btn-delete" onclick="event.stopPropagation(); app.deleteConversation('${conv.id}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `).join('');
        
        this.conversationsList.innerHTML = resultsInfo.outerHTML + conversationsHtml;
        
        // Add click listeners
        this.conversationsList.querySelectorAll('.conversation-item').forEach(item => {
            item.addEventListener('click', () => {
                const conversationId = item.dataset.conversationId;
                this.loadConversation(conversationId);
            });
        });
    }
    
    highlightText(text, query) {
        if (!query) return text;
        
        const regex = new RegExp(`(${query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
        return text.replace(regex, '<span class="search-highlight">$1</span>');
    }
    
    clearSearch() {
        this.searchInput.value = '';
        this.searchQuery = '';
        this.isSearching = false;
        this.clearSearchBtn.style.display = 'none';
        this.loadConversations();
    }
    
    // Avatar functionality
    initializeAvatars() {
        this.loadAvatarFromSettings();
        this.renderAvatarGrid();
    }
    
    loadAvatarFromSettings() {
        const savedAvatar = localStorage.getItem('chatbotAvatar');
        if (savedAvatar) {
            this.currentAvatar = JSON.parse(savedAvatar);
            this.updateAvatarDisplay();
        } else {
            // Set default avatar
            this.currentAvatar = this.predefinedAvatars[0];
            this.saveAvatarToSettings();
        }
    }
    
    saveAvatarToSettings() {
        if (this.currentAvatar) {
            localStorage.setItem('chatbotAvatar', JSON.stringify(this.currentAvatar));
        }
    }
    
    renderAvatarGrid() {
        const avatarGrid = document.getElementById('avatarGrid');
        if (!avatarGrid) return;
        
        avatarGrid.innerHTML = this.predefinedAvatars.map(avatar => `
            <div class="avatar-option ${this.currentAvatar && this.currentAvatar.id === avatar.id ? 'selected' : ''}" 
                 data-avatar-id="${avatar.id}" 
                 title="${avatar.name}">
                <img src="${avatar.svg}" alt="${avatar.name}">
            </div>
        `).join('');
        
        // Add click listeners
        avatarGrid.querySelectorAll('.avatar-option').forEach(option => {
            option.addEventListener('click', () => {
                const avatarId = option.dataset.avatarId;
                const avatar = this.predefinedAvatars.find(a => a.id === avatarId);
                if (avatar) {
                    this.selectAvatar(avatar);
                }
            });
        });
    }
    
    selectAvatar(avatar) {
        this.currentAvatar = avatar;
        this.updateAvatarDisplay();
        this.saveAvatarToSettings();
        this.renderAvatarGrid(); // Re-render to update selection
    }
    
    updateAvatarDisplay() {
        if (!this.currentAvatar) return;
        
        // Update preview in settings
        const preview = document.getElementById('currentAvatarPreview');
        if (preview) {
            preview.src = this.currentAvatar.svg;
        }
        
        // Update avatar in chat
        const botAvatar = document.getElementById('botAvatar');
        if (botAvatar) {
            botAvatar.src = this.currentAvatar.svg;
        }
        
        // Update all bot avatars in messages
        document.querySelectorAll('.bot-avatar-img').forEach(img => {
            img.src = this.currentAvatar.svg;
        });
    }
    
    handleAvatarUpload(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        // Validate file type
        if (!file.type.startsWith('image/')) {
            this.showError('Please select a valid image file.');
            return;
        }
        
        // Validate file size (max 2MB)
        if (file.size > 2 * 1024 * 1024) {
            this.showError('Image file is too large. Please select an image smaller than 2MB.');
            return;
        }
        
        const reader = new FileReader();
        reader.onload = (e) => {
            const customAvatar = {
                id: 'custom',
                name: 'Custom Avatar',
                svg: e.target.result
            };
            
            this.selectAvatar(customAvatar);
            this.showSuccess('Custom avatar uploaded successfully!');
        };
        
        reader.onerror = () => {
            this.showError('Failed to read the image file.');
        };
        
        reader.readAsDataURL(file);
        
        // Clear the input
        event.target.value = '';
    }
    
    formatModelInfo(info) {
        return `
            <div class="model-info">
                <div class="info-item">
                    <strong>Model Name:</strong>
                    <span>${info.model_name || 'N/A'}</span>
                </div>
                <div class="info-item">
                    <strong>Endpoint:</strong>
                    <span>${info.model_url || 'N/A'}</span>
                </div>
                <div class="info-item">
                    <strong>Max History:</strong>
                    <span>${info.max_history || 'N/A'}</span>
                </div>
                <div class="info-item">
                    <strong>Conversation Length:</strong>
                    <span>${info.conversation_length || 0}</span>
                </div>
            </div>
        `;
    }
    
    showError(message) {
        document.getElementById('errorMessage').textContent = message;
        this.errorToast.style.display = 'flex';
        setTimeout(() => {
            this.errorToast.style.display = 'none';
        }, 5000);
    }
    
    showSuccess(message) {
        document.getElementById('successMessage').textContent = message;
        this.successToast.style.display = 'flex';
        setTimeout(() => {
            this.successToast.style.display = 'none';
        }, 3000);
    }
    
    setupToastAutoHide() {
        // Auto-hide toasts after 5 seconds
        setTimeout(() => {
            this.errorToast.style.display = 'none';
        }, 5000);
        
        setTimeout(() => {
            this.successToast.style.display = 'none';
        }, 3000);
    }
    
    formatTime(date) {
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
    
    scrollToBottom() {
        setTimeout(() => {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }, 100);
    }
    
    // Auto-scroll when new messages are added
    observeNewMessages() {
        const observer = new MutationObserver(() => {
            this.scrollToBottom();
        });
        
        observer.observe(this.chatMessages, {
            childList: true,
            subtree: true
        });
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new ChatbotApp();
});

// Add some CSS for the model info display
const style = document.createElement('style');
style.textContent = `
    .model-info {
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }
    
    .info-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem;
        background: #f8f9fa;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    
    .info-item strong {
        color: #333;
        min-width: 150px;
    }
    
    .info-item span {
        color: #666;
        font-family: monospace;
        word-break: break-all;
    }
    
    .error {
        color: #f44336;
        text-align: center;
        padding: 1rem;
    }
`;
document.head.appendChild(style);
