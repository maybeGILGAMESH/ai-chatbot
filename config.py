"""
Configuration settings for the AI Chatbot.

This module contains configuration classes and default settings
for the AI chatbot application.
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class ModelConfig:
    """Configuration for the LLM model."""
    url: str = "http://10.162.1.92:5000/v1/chat/completions"
    name: str = "unsloth_Mistral-Small-3.2-24B-Instruct-2506-GGUF"
    api_key: str = "1234"
    timeout: int = 30
    max_tokens: Optional[int] = None
    temperature: float = 0.7


@dataclass
class ChatConfig:
    """Configuration for chat behavior."""
    max_history: int = 10
    system_prompt: str = "You are a helpful AI assistant. Provide clear, concise, and helpful responses."
    use_history: bool = True


@dataclass
class LoggingConfig:
    """Configuration for logging."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


class Config:
    """Main configuration class that loads settings from environment variables."""
    
    def __init__(self):
        self.model = ModelConfig()
        self.chat = ChatConfig()
        self.logging = LoggingConfig()
        
        # Load from environment variables if available
        self._load_from_env()
    
    def _load_from_env(self):
        """Load configuration from environment variables."""
        # Model configuration
        if os.getenv("LLM_URL"):
            self.model.url = os.getenv("LLM_URL")
        
        if os.getenv("LLM_MODEL_NAME"):
            self.model.name = os.getenv("LLM_MODEL_NAME")
        
        if os.getenv("LLM_API_KEY"):
            self.model.api_key = os.getenv("LLM_API_KEY")
        
        if os.getenv("LLM_TIMEOUT"):
            try:
                self.model.timeout = int(os.getenv("LLM_TIMEOUT"))
            except ValueError:
                pass
        
        if os.getenv("LLM_MAX_TOKENS"):
            try:
                self.model.max_tokens = int(os.getenv("LLM_MAX_TOKENS"))
            except ValueError:
                pass
        
        if os.getenv("LLM_TEMPERATURE"):
            try:
                self.model.temperature = float(os.getenv("LLM_TEMPERATURE"))
            except ValueError:
                pass
        
        # Chat configuration
        if os.getenv("CHAT_MAX_HISTORY"):
            try:
                self.chat.max_history = int(os.getenv("CHAT_MAX_HISTORY"))
            except ValueError:
                pass
        
        if os.getenv("CHAT_SYSTEM_PROMPT"):
            self.chat.system_prompt = os.getenv("CHAT_SYSTEM_PROMPT")
        
        if os.getenv("CHAT_USE_HISTORY"):
            self.chat.use_history = os.getenv("CHAT_USE_HISTORY").lower() in ("true", "1", "yes")
        
        # Logging configuration
        if os.getenv("LOG_LEVEL"):
            self.logging.level = os.getenv("LOG_LEVEL").upper()
        
        if os.getenv("LOG_FORMAT"):
            self.logging.format = os.getenv("LOG_FORMAT")
    
    def to_dict(self) -> dict:
        """Convert configuration to dictionary."""
        return {
            "model": {
                "url": self.model.url,
                "name": self.model.name,
                "api_key": self.model.api_key,
                "timeout": self.model.timeout,
                "max_tokens": self.model.max_tokens,
                "temperature": self.model.temperature,
            },
            "chat": {
                "max_history": self.chat.max_history,
                "system_prompt": self.chat.system_prompt,
                "use_history": self.chat.use_history,
            },
            "logging": {
                "level": self.logging.level,
                "format": self.logging.format,
            }
        }


# Default configuration instance
default_config = Config()
