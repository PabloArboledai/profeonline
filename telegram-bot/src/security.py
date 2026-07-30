"""
Security module for the Telegram Bot.
Handles user authentication, rate limiting, and input validation.
"""
import logging
import time
from functools import wraps
from typing import Callable, Dict, Set
from collections import defaultdict

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter to prevent abuse."""
    
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: Dict[int, list] = defaultdict(list)
    
    def is_allowed(self, user_id: int) -> bool:
        """Check if user is within rate limits."""
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        self._requests[user_id] = [
            req_time for req_time in self._requests[user_id]
            if req_time > window_start
        ]
        
        # Check if under limit
        if len(self._requests[user_id]) >= self.max_requests:
            return False
        
        # Record this request
        self._requests[user_id].append(now)
        return True
    
    def get_remaining(self, user_id: int) -> int:
        """Get remaining requests for user."""
        now = time.time()
        window_start = now - self.window_seconds
        
        current_requests = len([
            req_time for req_time in self._requests[user_id]
            if req_time > window_start
        ])
        
        return max(0, self.max_requests - current_requests)


class UserAuthenticator:
    """Handles user authentication via whitelist."""
    
    def __init__(self, allowed_user_ids: Set[int]):
        self._allowed_users = allowed_user_ids
        self._allow_all = len(allowed_user_ids) == 0
        if self._allow_all:
            logger.info("Authenticator initialized in OPEN mode - all users allowed")
        else:
            logger.info(f"Authenticator initialized with {len(allowed_user_ids)} allowed users")
    
    def is_authorized(self, user_id: int) -> bool:
        """Check if user is authorized. If whitelist is empty, allow all users."""
        # If no whitelist configured, allow everyone
        if self._allow_all:
            return True
        
        is_allowed = user_id in self._allowed_users
        if not is_allowed:
            logger.warning(f"Unauthorized access attempt from user_id: {user_id}")
        return is_allowed
    
    def add_user(self, user_id: int) -> None:
        """Add user to whitelist (for admin use)."""
        self._allowed_users.add(user_id)
        logger.info(f"Added user {user_id} to whitelist")
    
    def remove_user(self, user_id: int) -> None:
        """Remove user from whitelist."""
        self._allowed_users.discard(user_id)
        logger.info(f"Removed user {user_id} from whitelist")


def sanitize_input(text: str, max_length: int = 4096) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
    Args:
        text: Raw user input
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Truncate to max length
    text = text[:max_length]
    
    # Remove potential command injection characters
    # while preserving legitimate text
    dangerous_patterns = [
        "$(", "`", "&&", "||", ";", "|",
        "\n\n\n",  # Excessive newlines
    ]
    
    for pattern in dangerous_patterns:
        text = text.replace(pattern, "")
    
    return text.strip()


def validate_github_input(text: str) -> bool:
    """
    Validate input for GitHub operations.
    
    Args:
        text: Input text for GitHub API
        
    Returns:
        True if valid, False otherwise
    """
    if not text or len(text) > 1024:
        return False
    
    # Check for potentially dangerous patterns
    dangerous = ["<script", "javascript:", "data:", "vbscript:"]
    text_lower = text.lower()
    
    for pattern in dangerous:
        if pattern in text_lower:
            return False
    
    return True


def require_auth(authenticator: UserAuthenticator):
    """
    Decorator to require authentication for handlers.
    
    Usage:
        @require_auth(auth)
        async def my_handler(update, context):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(update, context, *args, **kwargs):
            user_id = update.effective_user.id
            if not authenticator.is_authorized(user_id):
                await update.message.reply_text(
                    "❌ No estás autorizado para usar este bot.\n"
                    "Contacta al administrador para solicitar acceso."
                )
                return
            return await func(update, context, *args, **kwargs)
        return wrapper
    return decorator


def require_rate_limit(rate_limiter: RateLimiter):
    """
    Decorator to apply rate limiting to handlers.
    
    Usage:
        @require_rate_limit(limiter)
        async def my_handler(update, context):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(update, context, *args, **kwargs):
            user_id = update.effective_user.id
            if not rate_limiter.is_allowed(user_id):
                await update.message.reply_text(
                    "⚠️ Has excedido el límite de mensajes.\n"
                    "Por favor espera un momento antes de continuar."
                )
                return
            return await func(update, context, *args, **kwargs)
        return wrapper
    return decorator
