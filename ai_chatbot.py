"""
AI Chatbot with Local LLM Integration

This module provides a chatbot class that can communicate with a local LLM model
running on a specified endpoint.
"""

import requests
import json
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass


@dataclass
class ChatMessage:
    """Represents a single message in the conversation."""
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: Optional[str] = None


class AIChatbot:
    """
    AI Chatbot that communicates with a local LLM model.
    
    This class handles the communication with a local LLM endpoint,
    manages conversation history, and provides a simple interface
    for chat interactions.
    """
    
    def __init__(self, 
                 model_url: str = "http://10.162.1.92:5000/v1/chat/completions",
                 model_name: str = "unsloth_Mistral-Small-3.2-24B-Instruct-2506-GGUF",
                 api_key: str = "1234",
                 max_history: int = 10):
        """
        Initialize the AI Chatbot.
        
        Args:
            model_url: URL of the local LLM endpoint
            model_name: Name of the model to use
            api_key: API key for authentication
            max_history: Maximum number of messages to keep in conversation history
        """
        self.model_url = model_url
        self.model_name = model_name
        self.api_key = api_key
        self.max_history = max_history
        self.conversation_history: List[ChatMessage] = []
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Test connection on initialization
        self._test_connection()
    
    def _test_connection(self) -> bool:
        """Test the connection to the LLM endpoint."""
        try:
            test_payload = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": "Hello"}]
            }
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.model_url, 
                headers=headers, 
                json=test_payload,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info("Successfully connected to LLM endpoint")
                return True
            else:
                self.logger.error(f"Connection test failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False
    
    def _llm_generate(self, task: str) -> str:
        """
        Send request to local LLM model.

        Args:
            task (str): task from LLM

        Returns:
            str: LLM output
        """
        url = self.model_url
        model_name = self.model_name
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"model": model_name, "messages": [{"role": "user", "content": task}]}
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            reply = response.json()["choices"][0]["message"]["content"]
            return reply
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            return f"Error: Failed to get response from LLM - {e}"
        except KeyError as e:
            self.logger.error(f"Unexpected response format: {e}")
            return "Error: Unexpected response format from LLM"
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            return f"Error: {e}"
    
    def _llm_generate_with_history(self, user_message: str) -> str:
        """
        Generate response using conversation history.
        
        Args:
            user_message: The user's message
            
        Returns:
            str: The AI's response
        """
        # Add user message to history
        self.conversation_history.append(ChatMessage(role="user", content=user_message))
        
        # Prepare messages for the API
        messages = []
        
        # Add system message if needed
        system_message = "You are a helpful AI assistant. Provide clear, concise, and helpful responses."
        messages.append({"role": "system", "content": system_message})
        
        # Add conversation history (limited by max_history)
        recent_history = self.conversation_history[-self.max_history:]
        for msg in recent_history:
            messages.append({"role": msg.role, "content": msg.content})
        
        # Make the API call
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": messages
        }
        
        try:
            response = requests.post(self.model_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            reply = response.json()["choices"][0]["message"]["content"]
            
            # Add AI response to history
            self.conversation_history.append(ChatMessage(role="assistant", content=reply))
            
            return reply
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            return f"Error: Failed to get response from LLM - {e}"
        except KeyError as e:
            self.logger.error(f"Unexpected response format: {e}")
            return "Error: Unexpected response format from LLM"
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            return f"Error: {e}"
    
    def chat(self, message: str, use_history: bool = True) -> str:
        """
        Send a message to the chatbot and get a response.
        
        Args:
            message: The user's message
            use_history: Whether to use conversation history
            
        Returns:
            str: The AI's response
        """
        if use_history:
            return self._llm_generate_with_history(message)
        else:
            return self._llm_generate(message)
    
    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history.clear()
        self.logger.info("Conversation history cleared")
    
    def get_history(self) -> List[Dict[str, str]]:
        """
        Get the conversation history.
        
        Returns:
            List of dictionaries containing role and content
        """
        return [
            {"role": msg.role, "content": msg.content} 
            for msg in self.conversation_history
        ]
    
    def set_system_prompt(self, prompt: str):
        """
        Set a system prompt for the conversation.
        
        Args:
            prompt: The system prompt to use
        """
        # Add or update system message at the beginning
        if self.conversation_history and self.conversation_history[0].role == "system":
            self.conversation_history[0].content = prompt
        else:
            self.conversation_history.insert(0, ChatMessage(role="system", content=prompt))
    
    def get_model_info(self) -> Dict[str, str]:
        """
        Get information about the current model configuration.
        
        Returns:
            Dictionary with model information
        """
        return {
            "model_url": self.model_url,
            "model_name": self.model_name,
            "max_history": self.max_history,
            "conversation_length": len(self.conversation_history)
        }


def main():
    """Example usage of the AI Chatbot."""
    # Initialize the chatbot
    bot = AIChatbot()
    
    print("AI Chatbot initialized!")
    print(f"Model: {bot.model_name}")
    print(f"Endpoint: {bot.model_url}")
    print("\nType 'quit' to exit, 'clear' to clear history, 'info' for model info")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == 'quit':
                print("Goodbye!")
                break
            elif user_input.lower() == 'clear':
                bot.clear_history()
                print("History cleared!")
                continue
            elif user_input.lower() == 'info':
                info = bot.get_model_info()
                print(f"Model Info: {json.dumps(info, indent=2)}")
                continue
            elif not user_input:
                continue
            
            # Get response from chatbot
            response = bot.chat(user_input)
            print(f"AI: {response}")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
