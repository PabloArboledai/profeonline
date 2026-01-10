"""
AI Handler module for the Telegram Bot.
Handles communication with AI providers (OpenAI, Anthropic, Local).
"""
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import asyncio

logger = logging.getLogger(__name__)


class Message:
    """Represents a chat message."""
    
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
    
    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}


class ConversationMemory:
    """Manages conversation history for context."""
    
    def __init__(self, max_messages: int = 20):
        self._history: Dict[int, List[Message]] = {}
        self._max_messages = max_messages
    
    def add_message(self, user_id: int, role: str, content: str) -> None:
        """Add a message to user's conversation history."""
        if user_id not in self._history:
            self._history[user_id] = []
        
        self._history[user_id].append(Message(role, content))
        
        # Keep only recent messages
        if len(self._history[user_id]) > self._max_messages:
            self._history[user_id] = self._history[user_id][-self._max_messages:]
    
    def get_history(self, user_id: int) -> List[Dict[str, str]]:
        """Get conversation history for a user."""
        if user_id not in self._history:
            return []
        return [msg.to_dict() for msg in self._history[user_id]]
    
    def clear_history(self, user_id: int) -> None:
        """Clear conversation history for a user."""
        if user_id in self._history:
            del self._history[user_id]


class AIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    async def generate_response(
        self,
        message: str,
        history: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """Generate a response from the AI."""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI API provider."""
    
    def __init__(self, api_key: str, model: str = "gpt-4-turbo", timeout: int = 60):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._client = None
    
    async def _get_client(self):
        """Lazy initialization of OpenAI client."""
        if self._client is None:
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package not installed. Run: pip install openai")
        return self._client
    
    async def generate_response(
        self,
        message: str,
        history: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """Generate response using OpenAI API."""
        client = await self._get_client()
        
        messages = []
        
        # Add system prompt
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        else:
            messages.append({
                "role": "system",
                "content": (
                    "Eres un asistente de IA amigable y útil para el proyecto ProfeOnline. "
                    "Puedes ayudar con preguntas sobre el repositorio, código, y tareas de desarrollo. "
                    "Responde en español cuando sea apropiado."
                )
            })
        
        # Add conversation history
        messages.extend(history)
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        try:
            response = await asyncio.wait_for(
                client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=2048,
                    temperature=0.7
                ),
                timeout=self.timeout
            )
            return response.choices[0].message.content
        except asyncio.TimeoutError:
            logger.error("OpenAI API timeout")
            return "⚠️ La solicitud tardó demasiado. Por favor, intenta de nuevo."
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return f"❌ Error al comunicarse con la IA: {str(e)}"


class AnthropicProvider(AIProvider):
    """Anthropic Claude API provider."""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229", timeout: int = 60):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._client = None
    
    async def _get_client(self):
        """Lazy initialization of Anthropic client."""
        if self._client is None:
            try:
                from anthropic import AsyncAnthropic
                self._client = AsyncAnthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")
        return self._client
    
    async def generate_response(
        self,
        message: str,
        history: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """Generate response using Anthropic API."""
        client = await self._get_client()
        
        system = system_prompt or (
            "Eres un asistente de IA amigable y útil para el proyecto ProfeOnline. "
            "Puedes ayudar con preguntas sobre el repositorio, código, y tareas de desarrollo. "
            "Responde en español cuando sea apropiado."
        )
        
        # Convert history format for Anthropic
        messages = []
        for msg in history:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        try:
            response = await asyncio.wait_for(
                client.messages.create(
                    model=self.model,
                    max_tokens=2048,
                    system=system,
                    messages=messages
                ),
                timeout=self.timeout
            )
            return response.content[0].text
        except asyncio.TimeoutError:
            logger.error("Anthropic API timeout")
            return "⚠️ La solicitud tardó demasiado. Por favor, intenta de nuevo."
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return f"❌ Error al comunicarse con la IA: {str(e)}"


class LocalProvider(AIProvider):
    """Local LLM provider (placeholder for Ollama/LLaMA integration)."""
    
    def __init__(self, model: str = "llama2", endpoint: str = "http://localhost:11434"):
        self.model = model
        self.endpoint = endpoint
    
    async def generate_response(
        self,
        message: str,
        history: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """Generate response using local LLM."""
        # Placeholder for local LLM integration
        return (
            "🔧 Proveedor local no configurado.\n"
            "Para usar un LLM local, instala Ollama y configura el endpoint."
        )


class AIHandler:
    """Main AI handler that manages providers and conversations."""
    
    def __init__(self, provider: AIProvider):
        self.provider = provider
        self.memory = ConversationMemory()
    
    async def chat(
        self,
        user_id: int,
        message: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Process a chat message and return AI response.
        
        Args:
            user_id: Telegram user ID
            message: User's message
            system_prompt: Optional custom system prompt
            
        Returns:
            AI response
        """
        # Get conversation history
        history = self.memory.get_history(user_id)
        
        # Generate response
        response = await self.provider.generate_response(
            message=message,
            history=history,
            system_prompt=system_prompt
        )
        
        # Save messages to history
        self.memory.add_message(user_id, "user", message)
        self.memory.add_message(user_id, "assistant", response)
        
        return response
    
    def clear_conversation(self, user_id: int) -> None:
        """Clear conversation history for a user."""
        self.memory.clear_history(user_id)


def create_ai_handler(
    provider_name: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    timeout: int = 60
) -> AIHandler:
    """
    Factory function to create an AI handler.
    
    Args:
        provider_name: Name of the provider (openai, anthropic, local)
        api_key: API key for the provider
        model: Model to use
        timeout: Timeout in seconds
        
    Returns:
        Configured AIHandler instance
    """
    provider_name = provider_name.lower()
    
    if provider_name == "openai":
        if not api_key:
            raise ValueError("OpenAI API key is required")
        provider = OpenAIProvider(
            api_key=api_key,
            model=model or "gpt-4-turbo",
            timeout=timeout
        )
    elif provider_name == "anthropic":
        if not api_key:
            raise ValueError("Anthropic API key is required")
        provider = AnthropicProvider(
            api_key=api_key,
            model=model or "claude-3-sonnet-20240229",
            timeout=timeout
        )
    elif provider_name == "local":
        provider = LocalProvider(model=model or "llama2")
    else:
        raise ValueError(f"Unknown AI provider: {provider_name}")
    
    return AIHandler(provider)
