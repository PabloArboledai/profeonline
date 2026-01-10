"""
AI Handler module for the Telegram Bot.
Handles communication with AI providers (OpenAI, Anthropic, Local).

Phase 4 Enhanced Features:
- Persistent conversation context with file storage
- Code review mode with specialized prompts
- Hybrid AI responses while Copilot processes
- Context summarization for long conversations
"""
import logging
import json
import os
import hashlib
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

# Storage for persistent context
CONTEXT_STORAGE_DIR = "conversation_contexts"


class Message:
    """Represents a chat message."""
    
    def __init__(self, role: str, content: str, timestamp: str = None, metadata: Dict = None):
        self.role = role
        self.content = content
        self.timestamp = timestamp or datetime.utcnow().isoformat()
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Message':
        return cls(
            role=data["role"],
            content=data["content"],
            timestamp=data.get("timestamp"),
            metadata=data.get("metadata", {})
        )


class PersistentConversationMemory:
    """
    Enhanced conversation memory with persistent storage.
    
    Features:
    - File-based persistence
    - Context summarization for long conversations
    - Topic tracking
    - Code context retention
    """
    
    def __init__(self, max_messages: int = 50, max_context_tokens: int = 4000):
        self._history: Dict[int, List[Message]] = {}
        self._max_messages = max_messages
        self._max_context_tokens = max_context_tokens
        self._context_metadata: Dict[int, Dict] = {}  # Store user context metadata
        self._ensure_storage_dir()
        self._load_all_contexts()
    
    def _ensure_storage_dir(self):
        """Ensure context storage directory exists."""
        if not os.path.exists(CONTEXT_STORAGE_DIR):
            os.makedirs(CONTEXT_STORAGE_DIR)
    
    def _get_user_file(self, user_id: int) -> str:
        """Get the file path for a user's context."""
        return os.path.join(CONTEXT_STORAGE_DIR, f"user_{user_id}.json")
    
    def _load_all_contexts(self):
        """Load all saved contexts on startup."""
        try:
            if not os.path.exists(CONTEXT_STORAGE_DIR):
                return
            
            for filename in os.listdir(CONTEXT_STORAGE_DIR):
                if filename.startswith("user_") and filename.endswith(".json"):
                    user_id = int(filename.replace("user_", "").replace(".json", ""))
                    self._load_user_context(user_id)
        except Exception as e:
            logger.error(f"Error loading contexts: {e}")
    
    def _load_user_context(self, user_id: int):
        """Load a specific user's context from file."""
        try:
            filepath = self._get_user_file(user_id)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._history[user_id] = [Message.from_dict(m) for m in data.get("messages", [])]
                    self._context_metadata[user_id] = data.get("metadata", {})
                    logger.info(f"Loaded context for user {user_id}: {len(self._history[user_id])} messages")
        except Exception as e:
            logger.error(f"Error loading context for user {user_id}: {e}")
            self._history[user_id] = []
            self._context_metadata[user_id] = {}
    
    def _save_user_context(self, user_id: int):
        """Save a user's context to file."""
        try:
            filepath = self._get_user_file(user_id)
            data = {
                "messages": [m.to_dict() for m in self._history.get(user_id, [])],
                "metadata": self._context_metadata.get(user_id, {}),
                "updated_at": datetime.utcnow().isoformat()
            }
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving context for user {user_id}: {e}")
    
    def add_message(self, user_id: int, role: str, content: str, metadata: Dict = None) -> None:
        """Add a message to user's conversation history."""
        if user_id not in self._history:
            self._history[user_id] = []
            self._context_metadata[user_id] = {"topics": [], "code_context": None}
        
        msg = Message(role, content, metadata=metadata)
        self._history[user_id].append(msg)
        
        # Update metadata
        self._update_context_metadata(user_id, content, metadata)
        
        # Keep only recent messages
        if len(self._history[user_id]) > self._max_messages:
            # Summarize old messages before removing
            self._summarize_old_messages(user_id)
        
        # Save to file
        self._save_user_context(user_id)
    
    def _update_context_metadata(self, user_id: int, content: str, metadata: Dict = None):
        """Update context metadata based on message content."""
        if user_id not in self._context_metadata:
            self._context_metadata[user_id] = {"topics": [], "code_context": None}
        
        meta = self._context_metadata[user_id]
        
        # Track code contexts
        if metadata and metadata.get("type") == "code":
            meta["code_context"] = {
                "code": content[:2000],  # Keep first 2000 chars
                "language": metadata.get("language", "unknown"),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Track topics (basic keyword extraction)
        keywords = self._extract_keywords(content)
        for kw in keywords:
            if kw not in meta["topics"]:
                meta["topics"].append(kw)
                if len(meta["topics"]) > 10:
                    meta["topics"].pop(0)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract basic keywords from text."""
        # Simple keyword extraction (in production, use NLP)
        code_keywords = ["función", "código", "error", "bug", "feature", "test", 
                        "python", "javascript", "api", "database", "deploy"]
        found = []
        text_lower = text.lower()
        for kw in code_keywords:
            if kw in text_lower:
                found.append(kw)
        return found[:3]
    
    def _summarize_old_messages(self, user_id: int):
        """Summarize older messages to preserve context while reducing size."""
        if len(self._history[user_id]) <= self._max_messages:
            return
        
        # Keep most recent messages and create summary of older ones
        old_messages = self._history[user_id][:-self._max_messages//2]
        recent_messages = self._history[user_id][-self._max_messages//2:]
        
        # Create summary
        summary_content = f"[Resumen de {len(old_messages)} mensajes anteriores]\n"
        for msg in old_messages[-5:]:  # Include last 5 of old messages in summary
            summary_content += f"- {msg.role}: {msg.content[:100]}...\n"
        
        summary = Message("system", summary_content, metadata={"type": "summary"})
        
        self._history[user_id] = [summary] + recent_messages
    
    def get_history(self, user_id: int, include_metadata: bool = False) -> List[Dict[str, Any]]:
        """Get conversation history for a user."""
        if user_id not in self._history:
            return []
        
        if include_metadata:
            return [msg.to_dict() for msg in self._history[user_id]]
        else:
            return [{"role": msg.role, "content": msg.content} for msg in self._history[user_id]]
    
    def get_context_metadata(self, user_id: int) -> Dict:
        """Get context metadata for a user."""
        return self._context_metadata.get(user_id, {})
    
    def get_code_context(self, user_id: int) -> Optional[Dict]:
        """Get the most recent code context for a user."""
        meta = self._context_metadata.get(user_id, {})
        return meta.get("code_context")
    
    def set_code_context(self, user_id: int, code: str, language: str = "unknown"):
        """Set code context for review/modification."""
        if user_id not in self._context_metadata:
            self._context_metadata[user_id] = {"topics": [], "code_context": None}
        
        self._context_metadata[user_id]["code_context"] = {
            "code": code[:5000],  # Limit size
            "language": language,
            "timestamp": datetime.utcnow().isoformat()
        }
        self._save_user_context(user_id)
    
    def clear_history(self, user_id: int) -> None:
        """Clear conversation history for a user."""
        if user_id in self._history:
            del self._history[user_id]
        if user_id in self._context_metadata:
            del self._context_metadata[user_id]
        
        # Remove file
        filepath = self._get_user_file(user_id)
        if os.path.exists(filepath):
            os.remove(filepath)
    
    def get_stats(self, user_id: int) -> Dict:
        """Get statistics about a user's conversation."""
        history = self._history.get(user_id, [])
        return {
            "total_messages": len(history),
            "topics": self._context_metadata.get(user_id, {}).get("topics", []),
            "has_code_context": bool(self._context_metadata.get(user_id, {}).get("code_context")),
            "first_message": history[0].timestamp if history else None,
            "last_message": history[-1].timestamp if history else None
        }


# Backwards compatibility alias
class ConversationMemory(PersistentConversationMemory):
    """Alias for backwards compatibility."""
    pass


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
    """
    Enhanced AI handler with Phase 4 features:
    - Persistent conversation context
    - Code review mode
    - Hybrid AI (fallback while Copilot processes)
    - Context-aware prompts
    """
    
    # Specialized system prompts
    CODE_REVIEW_PROMPT = """Eres un experto revisor de código. Tu tarea es:
1. Analizar el código proporcionado
2. Identificar posibles bugs, problemas de seguridad, o mejoras de rendimiento
3. Sugerir mejoras siguiendo las mejores prácticas
4. Proporcionar ejemplos de código corregido cuando sea útil

Responde de forma estructurada:
- 🔍 Análisis general
- ⚠️ Problemas encontrados
- ✅ Sugerencias de mejora
- 💡 Código mejorado (si aplica)

Responde en español."""

    CODE_MODIFY_PROMPT = """Eres un programador experto. Tu tarea es modificar el código según las instrucciones del usuario.
- Mantén el estilo del código original
- Agrega comentarios explicativos
- Asegúrate de que el código sea funcional
- Explica brevemente los cambios realizados

Responde en español y muestra el código modificado completo."""

    EXPLAIN_PROMPT = """Eres un profesor de programación paciente y didáctico.
Explica el código o concepto de forma clara y con ejemplos.
- Usa analogías cuando sea útil
- Divide explicaciones complejas en pasos simples
- Responde en español"""

    COPILOT_BRIDGE_PROMPT = """Eres un asistente temporal mientras GitHub Copilot procesa la solicitud del usuario.
Proporciona una respuesta preliminar basada en la pregunta.
Indica que una respuesta más detallada de Copilot llegará pronto.
Responde en español y sé conciso."""
    
    def __init__(self, provider: AIProvider, secondary_provider: AIProvider = None):
        self.provider = provider
        self.secondary_provider = secondary_provider  # For hybrid mode
        self.memory = PersistentConversationMemory()
        self._mode: Dict[int, str] = {}  # User modes: normal, code_review, explain
    
    def set_mode(self, user_id: int, mode: str):
        """Set the conversation mode for a user."""
        self._mode[user_id] = mode
    
    def get_mode(self, user_id: int) -> str:
        """Get the conversation mode for a user."""
        return self._mode.get(user_id, "normal")
    
    def _get_system_prompt(self, user_id: int, custom_prompt: str = None) -> str:
        """Get the appropriate system prompt based on mode and context."""
        if custom_prompt:
            return custom_prompt
        
        mode = self.get_mode(user_id)
        
        if mode == "code_review":
            return self.CODE_REVIEW_PROMPT
        elif mode == "code_modify":
            return self.CODE_MODIFY_PROMPT
        elif mode == "explain":
            return self.EXPLAIN_PROMPT
        elif mode == "copilot_bridge":
            return self.COPILOT_BRIDGE_PROMPT
        else:
            # Default prompt with context awareness
            meta = self.memory.get_context_metadata(user_id)
            topics = meta.get("topics", [])
            
            prompt = (
                "Eres un asistente de IA amigable y útil para el proyecto ProfeOnline. "
                "Puedes ayudar con preguntas sobre el repositorio, código, y tareas de desarrollo. "
                "Responde en español cuando sea apropiado."
            )
            
            if topics:
                prompt += f"\n\nContexto: El usuario ha estado hablando sobre: {', '.join(topics)}"
            
            code_ctx = meta.get("code_context")
            if code_ctx:
                prompt += f"\n\nEl usuario tiene código activo en {code_ctx.get('language', 'unknown')} del {code_ctx.get('timestamp', 'recientemente')[:10]}"
            
            return prompt
    
    async def chat(
        self,
        user_id: int,
        message: str,
        system_prompt: Optional[str] = None,
        metadata: Dict = None
    ) -> str:
        """
        Process a chat message and return AI response.
        
        Args:
            user_id: Telegram user ID
            message: User's message
            system_prompt: Optional custom system prompt
            metadata: Optional message metadata
            
        Returns:
            AI response
        """
        # Get conversation history
        history = self.memory.get_history(user_id)
        
        # Get appropriate system prompt
        prompt = self._get_system_prompt(user_id, system_prompt)
        
        # Generate response
        response = await self.provider.generate_response(
            message=message,
            history=history,
            system_prompt=prompt
        )
        
        # Save messages to history with metadata
        self.memory.add_message(user_id, "user", message, metadata)
        self.memory.add_message(user_id, "assistant", response)
        
        return response
    
    async def review_code(
        self,
        user_id: int,
        code: str,
        instruction: str = "Revisa este código",
        language: str = "auto"
    ) -> str:
        """
        Review code and provide feedback.
        
        Args:
            user_id: Telegram user ID
            code: Code to review
            instruction: Specific instruction for review
            language: Programming language
            
        Returns:
            Code review response
        """
        # Store code context
        self.memory.set_code_context(user_id, code, language)
        
        # Format message
        message = f"{instruction}\n\nLenguaje: {language}\n\n```\n{code}\n```"
        
        # Set mode temporarily
        original_mode = self.get_mode(user_id)
        self.set_mode(user_id, "code_review")
        
        # Get response
        response = await self.chat(
            user_id,
            message,
            metadata={"type": "code", "language": language}
        )
        
        # Restore mode
        self.set_mode(user_id, original_mode)
        
        return response
    
    async def modify_code(
        self,
        user_id: int,
        code: str,
        instruction: str,
        language: str = "auto"
    ) -> str:
        """
        Modify code based on instruction.
        
        Args:
            user_id: Telegram user ID
            code: Code to modify
            instruction: Modification instruction
            language: Programming language
            
        Returns:
            Modified code and explanation
        """
        # Store code context
        self.memory.set_code_context(user_id, code, language)
        
        # Format message
        message = f"Modifica el siguiente código: {instruction}\n\nLenguaje: {language}\n\n```\n{code}\n```"
        
        # Set mode temporarily
        original_mode = self.get_mode(user_id)
        self.set_mode(user_id, "code_modify")
        
        # Get response
        response = await self.chat(
            user_id,
            message,
            metadata={"type": "code", "language": language}
        )
        
        # Restore mode
        self.set_mode(user_id, original_mode)
        
        return response
    
    async def explain_code(
        self,
        user_id: int,
        code: str,
        question: str = "Explica este código",
        language: str = "auto"
    ) -> str:
        """
        Explain code in detail.
        
        Args:
            user_id: Telegram user ID
            code: Code to explain
            question: Specific question about the code
            language: Programming language
            
        Returns:
            Code explanation
        """
        # Store code context
        self.memory.set_code_context(user_id, code, language)
        
        # Format message
        message = f"{question}\n\n```{language}\n{code}\n```"
        
        # Set mode temporarily
        original_mode = self.get_mode(user_id)
        self.set_mode(user_id, "explain")
        
        # Get response
        response = await self.chat(
            user_id,
            message,
            metadata={"type": "code", "language": language}
        )
        
        # Restore mode
        self.set_mode(user_id, original_mode)
        
        return response
    
    async def get_quick_response(
        self,
        user_id: int,
        message: str,
        copilot_processing: bool = True
    ) -> str:
        """
        Get a quick response while Copilot processes.
        Uses secondary provider if available for faster response.
        
        Args:
            user_id: Telegram user ID
            message: User's message
            copilot_processing: Whether Copilot is still processing
            
        Returns:
            Quick preliminary response
        """
        # Set bridge mode
        original_mode = self.get_mode(user_id)
        self.set_mode(user_id, "copilot_bridge")
        
        # Use secondary provider if available for speed
        provider = self.secondary_provider or self.provider
        
        # Get conversation history
        history = self.memory.get_history(user_id)
        
        # Generate quick response
        try:
            response = await provider.generate_response(
                message=message,
                history=history[-3:],  # Use only last 3 messages for speed
                system_prompt=self.COPILOT_BRIDGE_PROMPT
            )
            
            if copilot_processing:
                response += "\n\n⏳ _Respuesta completa de Copilot en camino..._"
        
        except Exception as e:
            logger.error(f"Error in quick response: {e}")
            response = "⏳ Tu solicitud está siendo procesada por Copilot. Recibirás una respuesta pronto."
        
        # Restore mode
        self.set_mode(user_id, original_mode)
        
        return response
    
    def get_conversation_stats(self, user_id: int) -> Dict:
        """Get conversation statistics for a user."""
        return self.memory.get_stats(user_id)
    
    def clear_conversation(self, user_id: int) -> None:
        """Clear conversation history for a user."""
        self.memory.clear_history(user_id)
        if user_id in self._mode:
            del self._mode[user_id]


def create_ai_handler(
    provider_name: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    timeout: int = 60,
    secondary_provider_name: Optional[str] = None,
    secondary_api_key: Optional[str] = None
) -> 'EnhancedAIHandler':
    """
    Factory function to create an AI handler.
    
    Args:
        provider_name: Name of the provider (openai, anthropic, local)
        api_key: API key for the provider
        model: Model to use
        timeout: Timeout in seconds
        secondary_provider_name: Optional secondary provider for hybrid mode
        secondary_api_key: API key for secondary provider
        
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
    
    # Create secondary provider if specified
    secondary_provider = None
    if secondary_provider_name and secondary_api_key:
        try:
            if secondary_provider_name == "openai":
                secondary_provider = OpenAIProvider(
                    api_key=secondary_api_key,
                    model="gpt-3.5-turbo",  # Faster model for quick responses
                    timeout=30
                )
            elif secondary_provider_name == "anthropic":
                secondary_provider = AnthropicProvider(
                    api_key=secondary_api_key,
                    model="claude-3-haiku-20240307",  # Faster model
                    timeout=30
                )
        except Exception as e:
            logger.warning(f"Could not create secondary provider: {e}")
    
    return EnhancedAIHandler(provider, secondary_provider)


# Alias for backwards compatibility
EnhancedAIHandler = AIHandler
