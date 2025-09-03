#!/usr/bin/env python3
"""
Example usage of the AI Chatbot.

This script demonstrates various ways to use the AI chatbot,
including basic chat, configuration, and advanced features.
"""

import sys
import json
from ai_chatbot import AIChatbot
from config import default_config


def basic_chat_example():
    """Basic chat example."""
    print("=== Basic Chat Example ===")
    
    # Initialize chatbot with default settings
    bot = AIChatbot()
    
    # Simple conversation
    messages = [
        "Hello! How are you?",
        "What's the weather like today?",
        "Can you help me with Python programming?"
    ]
    
    for message in messages:
        print(f"\nUser: {message}")
        response = bot.chat(message)
        print(f"AI: {response}")
    
    print(f"\nConversation history length: {len(bot.get_history())}")


def configuration_example():
    """Example using custom configuration."""
    print("\n=== Configuration Example ===")
    
    # Initialize with custom settings
    bot = AIChatbot(
        model_url="http://10.162.1.92:5000/v1/chat/completions",
        model_name="unsloth_Mistral-Small-3.2-24B-Instruct-2506-GGUF",
        api_key="1234",
        max_history=5
    )
    
    # Set a custom system prompt
    bot.set_system_prompt("You are a helpful coding assistant. Always provide code examples when relevant.")
    
    # Test the configuration
    print("Model info:")
    info = bot.get_model_info()
    print(json.dumps(info, indent=2))
    
    # Test with a coding question
    response = bot.chat("How do I create a list in Python?")
    print(f"\nAI Response: {response}")


def conversation_history_example():
    """Example demonstrating conversation history management."""
    print("\n=== Conversation History Example ===")
    
    bot = AIChatbot(max_history=3)
    
    # Simulate a conversation
    conversation = [
        "My name is Alice",
        "What's my name?",
        "I like programming in Python",
        "What programming language do I like?",
        "I also know JavaScript",
        "What languages do I know?"
    ]
    
    for i, message in enumerate(conversation):
        print(f"\nTurn {i+1}:")
        print(f"User: {message}")
        response = bot.chat(message)
        print(f"AI: {response}")
        
        # Show current history length
        print(f"History length: {len(bot.get_history())}")
    
    # Show full history
    print("\nFull conversation history:")
    history = bot.get_history()
    for i, msg in enumerate(history):
        print(f"{i+1}. {msg['role']}: {msg['content']}")


def error_handling_example():
    """Example demonstrating error handling."""
    print("\n=== Error Handling Example ===")
    
    # Initialize with invalid URL to test error handling
    bot = AIChatbot(
        model_url="http://invalid-url:5000/v1/chat/completions",
        model_name="test-model"
    )
    
    # This should return an error message
    response = bot.chat("Hello")
    print(f"Response with invalid URL: {response}")


def interactive_chat():
    """Interactive chat session."""
    print("\n=== Interactive Chat Session ===")
    print("Type 'quit' to exit, 'clear' to clear history, 'info' for model info")
    print("-" * 50)
    
    bot = AIChatbot()
    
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


def main():
    """Run all examples."""
    print("AI Chatbot Examples")
    print("=" * 50)
    
    try:
        # Run examples
        basic_chat_example()
        configuration_example()
        conversation_history_example()
        error_handling_example()
        
        # Ask if user wants interactive session
        print("\n" + "=" * 50)
        choice = input("Would you like to start an interactive chat session? (y/n): ").strip().lower()
        if choice in ('y', 'yes'):
            interactive_chat()
        
    except Exception as e:
        print(f"Error running examples: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
