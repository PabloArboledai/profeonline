"""
Copilot Bridge module for the Telegram Bot.
Handles the bridge between Telegram and GitHub Copilot via Issues/PRs.
"""
import logging
import json
import os
from typing import Optional, Dict, List
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)

# File to store pending requests (in production, use a database)
PENDING_REQUESTS_FILE = "pending_copilot_requests.json"


@dataclass
class CopilotRequest:
    """Represents a request sent to Copilot via GitHub Issue."""
    telegram_user_id: int
    telegram_chat_id: int
    telegram_username: str
    github_issue_number: int
    github_issue_url: str
    request_message: str
    created_at: str
    status: str = "pending"  # pending, responded, closed
    response: Optional[str] = None
    responded_at: Optional[str] = None


class CopilotBridge:
    """
    Bridge between Telegram and GitHub Copilot.
    
    Flow:
    1. User sends message via /copilot command in Telegram
    2. Bot creates a GitHub Issue with the message, tagged for Copilot
    3. Copilot coding agent responds to the issue
    4. GitHub Action detects response and notifies Telegram bot
    5. Bot sends the response back to the user in Telegram
    """
    
    COPILOT_LABEL = "copilot-request"
    TELEGRAM_LABEL = "from-telegram"
    
    def __init__(self, github_handler):
        """
        Initialize the Copilot Bridge.
        
        Args:
            github_handler: GitHubHandler instance for API operations
        """
        self.github = github_handler
        self._pending_requests: Dict[int, CopilotRequest] = {}
        self._load_pending_requests()
    
    def _load_pending_requests(self):
        """Load pending requests from file."""
        try:
            if os.path.exists(PENDING_REQUESTS_FILE):
                with open(PENDING_REQUESTS_FILE, 'r') as f:
                    data = json.load(f)
                    for issue_num, req_data in data.items():
                        self._pending_requests[int(issue_num)] = CopilotRequest(**req_data)
                logger.info(f"Loaded {len(self._pending_requests)} pending requests")
        except Exception as e:
            logger.error(f"Error loading pending requests: {e}")
            self._pending_requests = {}
    
    def _save_pending_requests(self):
        """Save pending requests to file."""
        try:
            data = {
                str(issue_num): asdict(req) 
                for issue_num, req in self._pending_requests.items()
            }
            with open(PENDING_REQUESTS_FILE, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving pending requests: {e}")
    
    def create_copilot_request(
        self,
        telegram_user_id: int,
        telegram_chat_id: int,
        telegram_username: str,
        message: str
    ) -> Optional[CopilotRequest]:
        """
        Create a GitHub Issue to request Copilot assistance.
        
        Args:
            telegram_user_id: Telegram user ID
            telegram_chat_id: Telegram chat ID for response
            telegram_username: Telegram username
            message: The request/instruction for Copilot
            
        Returns:
            CopilotRequest object if successful, None otherwise
        """
        try:
            # Format the issue body for Copilot
            issue_title = f"[Telegram Request] {message[:50]}{'...' if len(message) > 50 else ''}"
            issue_body = self._format_issue_body(telegram_username, message)
            
            # Create the issue with special labels
            issue = self.github.create_issue(
                title=issue_title,
                body=issue_body,
                labels=[self.COPILOT_LABEL, self.TELEGRAM_LABEL]
            )
            
            if not issue:
                logger.error("Failed to create GitHub issue")
                return None
            
            # Create and store the request
            request = CopilotRequest(
                telegram_user_id=telegram_user_id,
                telegram_chat_id=telegram_chat_id,
                telegram_username=telegram_username,
                github_issue_number=issue.number,
                github_issue_url=issue.url,
                request_message=message,
                created_at=datetime.utcnow().isoformat()
            )
            
            self._pending_requests[issue.number] = request
            self._save_pending_requests()
            
            logger.info(f"Created Copilot request: Issue #{issue.number}")
            return request
            
        except Exception as e:
            logger.error(f"Error creating Copilot request: {e}")
            return None
    
    def _format_issue_body(self, username: str, message: str) -> str:
        """Format the issue body for Copilot to understand."""
        return f"""## 📱 Solicitud desde Telegram

**Usuario:** @{username}
**Fecha:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

---

### 📝 Instrucción/Solicitud:

{message}

---

### 🤖 Para GitHub Copilot:

Por favor, procesa esta solicitud del usuario. Cuando termines:
1. Responde en este issue con tu respuesta completa
2. Si hiciste cambios al código, menciona los archivos modificados
3. Si creaste un PR, incluye el enlace

**Nota:** Esta solicitud viene de la integración Telegram-Copilot.
El usuario recibirá tu respuesta automáticamente en Telegram.

---
_Etiquetas: `{self.COPILOT_LABEL}`, `{self.TELEGRAM_LABEL}`_
"""
    
    def get_pending_request(self, issue_number: int) -> Optional[CopilotRequest]:
        """Get a pending request by issue number."""
        return self._pending_requests.get(issue_number)
    
    def get_user_pending_requests(self, telegram_user_id: int) -> List[CopilotRequest]:
        """Get all pending requests for a user."""
        return [
            req for req in self._pending_requests.values()
            if req.telegram_user_id == telegram_user_id and req.status == "pending"
        ]
    
    def mark_as_responded(
        self,
        issue_number: int,
        response: str
    ) -> Optional[CopilotRequest]:
        """
        Mark a request as responded.
        
        Args:
            issue_number: GitHub issue number
            response: Copilot's response text
            
        Returns:
            Updated CopilotRequest or None if not found
        """
        if issue_number not in self._pending_requests:
            return None
        
        request = self._pending_requests[issue_number]
        request.status = "responded"
        request.response = response
        request.responded_at = datetime.utcnow().isoformat()
        
        self._save_pending_requests()
        logger.info(f"Marked request #{issue_number} as responded")
        
        return request
    
    def mark_as_closed(self, issue_number: int) -> bool:
        """Mark a request as closed."""
        if issue_number not in self._pending_requests:
            return False
        
        self._pending_requests[issue_number].status = "closed"
        self._save_pending_requests()
        return True
    
    def format_request_status(self, request: CopilotRequest) -> str:
        """Format a request status for Telegram display."""
        status_emoji = {
            "pending": "⏳",
            "responded": "✅",
            "closed": "🔒"
        }
        
        emoji = status_emoji.get(request.status, "❓")
        
        message = (
            f"{emoji} **Solicitud #{request.github_issue_number}**\n\n"
            f"📝 {request.request_message[:100]}{'...' if len(request.request_message) > 100 else ''}\n"
            f"📅 {request.created_at[:10]}\n"
            f"🔗 {request.github_issue_url}\n"
            f"📊 Estado: {request.status}"
        )
        
        if request.response:
            message += f"\n\n**Respuesta:**\n{request.response[:500]}{'...' if len(request.response) > 500 else ''}"
        
        return message
    
    def format_response_notification(self, request: CopilotRequest) -> str:
        """Format a response notification for Telegram."""
        return (
            f"🤖 **¡Copilot ha respondido!**\n\n"
            f"📋 Issue #{request.github_issue_number}\n"
            f"📝 Tu solicitud: {request.request_message[:100]}...\n\n"
            f"**Respuesta:**\n{request.response}\n\n"
            f"🔗 Ver en GitHub: {request.github_issue_url}"
        )
