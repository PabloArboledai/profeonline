"""
Main Telegram Bot module.
Integrates all components: AI, GitHub, Security, and Copilot Bridge.
"""
import logging
import sys
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from config import get_settings, Settings
from security import (
    UserAuthenticator,
    RateLimiter,
    require_auth,
    require_rate_limit,
    sanitize_input,
    validate_github_input
)
from ai_handler import create_ai_handler, AIHandler
from github_handler import GitHubHandler
from copilot_bridge import CopilotBridge

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class ProfeOnlineBot:
    """Main bot class that orchestrates all functionality."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        
        # Initialize security components
        self.authenticator = UserAuthenticator(set(settings.allowed_user_ids))
        self.rate_limiter = RateLimiter(
            max_requests=settings.rate_limit_per_minute,
            window_seconds=60
        )
        
        # Initialize AI handler
        self.ai_handler: Optional[AIHandler] = None
        if settings.ai_provider == "openai" and settings.openai_api_key:
            self.ai_handler = create_ai_handler(
                provider_name="openai",
                api_key=settings.openai_api_key,
                model=settings.ai_model,
                timeout=settings.ai_timeout
            )
        elif settings.ai_provider == "anthropic" and settings.anthropic_api_key:
            self.ai_handler = create_ai_handler(
                provider_name="anthropic",
                api_key=settings.anthropic_api_key,
                model=settings.ai_model,
                timeout=settings.ai_timeout
            )
        else:
            logger.warning("No AI provider configured. AI features will be disabled.")
        
        # Initialize GitHub handler
        self.github_handler: Optional[GitHubHandler] = None
        if settings.github_pat:
            self.github_handler = GitHubHandler(
                token=settings.github_pat,
                repo=settings.github_repo
            )
        else:
            logger.warning("No GitHub PAT configured. GitHub features will be disabled.")
        
        # Initialize Copilot Bridge
        self.copilot_bridge: Optional[CopilotBridge] = None
        if self.github_handler:
            self.copilot_bridge = CopilotBridge(self.github_handler)
            logger.info("Copilot Bridge initialized")
        else:
            logger.warning("Copilot Bridge disabled (requires GitHub PAT)")
        
        # Initialize Telegram application
        self.app = Application.builder().token(settings.telegram_bot_token).build()
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all command and message handlers."""
        # Command handlers
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(CommandHandler("chat", self.chat_command))
        self.app.add_handler(CommandHandler("clear", self.clear_command))
        self.app.add_handler(CommandHandler("status", self.status_command))
        self.app.add_handler(CommandHandler("issues", self.issues_command))
        self.app.add_handler(CommandHandler("prs", self.prs_command))
        self.app.add_handler(CommandHandler("commits", self.commits_command))
        self.app.add_handler(CommandHandler("create_issue", self.create_issue_command))
        self.app.add_handler(CommandHandler("myid", self.myid_command))
        
        # Copilot Bridge commands
        self.app.add_handler(CommandHandler("copilot", self.copilot_command))
        self.app.add_handler(CommandHandler("pending", self.pending_command))
        
        # Message handler for direct chat
        self.app.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            self.handle_message
        ))
        
        # Error handler
        self.app.add_error_handler(self.error_handler)
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user = update.effective_user
        user_id = user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text(
                f"👋 ¡Hola {user.first_name}!\n\n"
                f"Este bot es privado y requiere autorización.\n"
                f"Tu ID de Telegram es: `{user_id}`\n\n"
                f"Contacta al administrador para solicitar acceso.",
                parse_mode="Markdown"
            )
            return
        
        await update.message.reply_text(
            f"👋 ¡Hola {user.first_name}! Bienvenido a ProfeOnline Bot.\n\n"
            f"🤖 Soy tu asistente de IA para el proyecto ProfeOnline.\n"
            f"Puedo ayudarte con:\n\n"
            f"💬 **Chat con IA** - Conversa conmigo sobre cualquier tema\n"
            f"📊 **GitHub** - Consulta issues, PRs, commits del repo\n\n"
            f"Usa /help para ver todos los comandos disponibles.",
            parse_mode="Markdown"
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_text = """
🤖 **ProfeOnline Bot - Comandos**

**🤖 Copilot (GitHub):**
• `/copilot <mensaje>` - Envía solicitud a GitHub Copilot
• `/pending` - Ver solicitudes pendientes a Copilot

**💬 Chat con IA:**
• `/chat <mensaje>` - Envía un mensaje a la IA
• `/clear` - Limpia el historial de conversación
• O simplemente escribe un mensaje directo

**📊 GitHub:**
• `/status` - Estado del repositorio
• `/issues` - Lista issues abiertos
• `/prs` - Lista pull requests abiertos
• `/commits` - Commits recientes
• `/create_issue <título>` - Crear nuevo issue

**⚙️ Otros:**
• `/start` - Mensaje de bienvenida
• `/help` - Esta ayuda
• `/myid` - Obtener tu ID de Telegram

📝 **Tip:** Usa `/copilot` para comunicarte con GitHub Copilot y trabajar en el repositorio.
"""
        await update.message.reply_text(help_text, parse_mode="Markdown")
    
    async def chat_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /chat command - Send message to AI."""
        user_id = update.effective_user.id
        
        # Check authorization
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        # Check rate limit
        if not self.rate_limiter.is_allowed(user_id):
            await update.message.reply_text("⚠️ Has excedido el límite de mensajes. Espera un momento.")
            return
        
        # Check if AI is configured
        if not self.ai_handler:
            await update.message.reply_text("⚠️ El módulo de IA no está configurado.")
            return
        
        # Get message text
        message_text = " ".join(context.args) if context.args else ""
        if not message_text:
            await update.message.reply_text("📝 Uso: `/chat <tu mensaje>`", parse_mode="Markdown")
            return
        
        # Sanitize input
        message_text = sanitize_input(message_text)
        
        # Send typing indicator
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        # Get AI response
        response = await self.ai_handler.chat(user_id, message_text)
        
        await update.message.reply_text(f"🤖 {response}")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle direct messages (non-command)."""
        user_id = update.effective_user.id
        
        # Check authorization
        if not self.authenticator.is_authorized(user_id):
            return  # Silently ignore unauthorized users
        
        # Check rate limit
        if not self.rate_limiter.is_allowed(user_id):
            await update.message.reply_text("⚠️ Has excedido el límite de mensajes.")
            return
        
        # Check if AI is configured
        if not self.ai_handler:
            await update.message.reply_text(
                "⚠️ El módulo de IA no está configurado.\n"
                "Usa los comandos de GitHub: /status, /issues, /prs"
            )
            return
        
        # Get and sanitize message
        message_text = sanitize_input(update.message.text)
        
        # Send typing indicator
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        # Get AI response
        response = await self.ai_handler.chat(user_id, message_text)
        
        await update.message.reply_text(f"🤖 {response}")
    
    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /clear command - Clear conversation history."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if self.ai_handler:
            self.ai_handler.clear_conversation(user_id)
            await update.message.reply_text("🧹 Historial de conversación limpiado.")
        else:
            await update.message.reply_text("⚠️ El módulo de IA no está configurado.")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command - Show repository status."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.github_handler:
            await update.message.reply_text("⚠️ El módulo de GitHub no está configurado.")
            return
        
        status = self.github_handler.format_repo_status()
        await update.message.reply_text(status, parse_mode="Markdown")
    
    async def issues_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /issues command - List open issues."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.github_handler:
            await update.message.reply_text("⚠️ El módulo de GitHub no está configurado.")
            return
        
        issues = self.github_handler.get_issues()
        message = self.github_handler.format_issues_message(issues)
        await update.message.reply_text(message, parse_mode="Markdown")
    
    async def prs_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /prs command - List open pull requests."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.github_handler:
            await update.message.reply_text("⚠️ El módulo de GitHub no está configurado.")
            return
        
        prs = self.github_handler.get_pull_requests()
        message = self.github_handler.format_prs_message(prs)
        await update.message.reply_text(message, parse_mode="Markdown")
    
    async def commits_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /commits command - List recent commits."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.github_handler:
            await update.message.reply_text("⚠️ El módulo de GitHub no está configurado.")
            return
        
        commits = self.github_handler.get_commits()
        message = self.github_handler.format_commits_message(commits)
        await update.message.reply_text(message, parse_mode="Markdown")
    
    async def create_issue_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /create_issue command - Create a new issue."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.github_handler:
            await update.message.reply_text("⚠️ El módulo de GitHub no está configurado.")
            return
        
        # Get issue title
        title = " ".join(context.args) if context.args else ""
        if not title:
            await update.message.reply_text(
                "📝 Uso: `/create_issue <título del issue>`",
                parse_mode="Markdown"
            )
            return
        
        # Validate input
        if not validate_github_input(title):
            await update.message.reply_text("❌ El título contiene caracteres no permitidos.")
            return
        
        # Create issue with sanitized user info
        username = update.effective_user.username
        if username:
            # Sanitize username to prevent injection
            username = sanitize_input(str(username), max_length=100)
        creator_info = f"@{username}" if username else f"user_id:{user_id}"
        
        issue = self.github_handler.create_issue(
            title=title,
            body=f"Issue creado via Telegram por {creator_info}"
        )
        
        if issue:
            await update.message.reply_text(
                f"✅ Issue creado exitosamente!\n\n"
                f"**#{issue.number}** - {issue.title}\n"
                f"🔗 {issue.url}",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text("❌ No se pudo crear el issue.")
    
    async def myid_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /myid command - Show user's Telegram ID."""
        user = update.effective_user
        await update.message.reply_text(
            f"👤 **Tu información:**\n\n"
            f"ID: `{user.id}`\n"
            f"Username: @{user.username or 'N/A'}\n"
            f"Nombre: {user.first_name} {user.last_name or ''}",
            parse_mode="Markdown"
        )
    
    async def copilot_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /copilot command - Send request to GitHub Copilot via Issue."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.rate_limiter.is_allowed(user_id):
            await update.message.reply_text("⚠️ Has excedido el límite de mensajes.")
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text(
                "⚠️ El puente con Copilot no está configurado.\n"
                "Se necesita configurar GITHUB_PAT para esta funcionalidad."
            )
            return
        
        # Get the message
        message_text = " ".join(context.args) if context.args else ""
        if not message_text:
            await update.message.reply_text(
                "🤖 **Comando /copilot**\n\n"
                "Envía una solicitud a GitHub Copilot.\n\n"
                "**Uso:** `/copilot <tu mensaje o instrucción>`\n\n"
                "**Ejemplos:**\n"
                "• `/copilot Crea una función para validar emails`\n"
                "• `/copilot Revisa el código de bot.py y sugiere mejoras`\n"
                "• `/copilot Agrega tests para el módulo de seguridad`\n\n"
                "Copilot responderá en un issue de GitHub y recibirás la notificación aquí.",
                parse_mode="Markdown"
            )
            return
        
        # Sanitize input
        message_text = sanitize_input(message_text, max_length=2000)
        
        # Validate input
        if not validate_github_input(message_text):
            await update.message.reply_text("❌ El mensaje contiene caracteres no permitidos.")
            return
        
        # Send "processing" message
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        # Create the Copilot request
        user = update.effective_user
        request = self.copilot_bridge.create_copilot_request(
            telegram_user_id=user.id,
            telegram_chat_id=update.effective_chat.id,
            telegram_username=user.username or str(user.id),
            message=message_text
        )
        
        if request:
            await update.message.reply_text(
                f"✅ **Solicitud enviada a Copilot**\n\n"
                f"📋 Issue #{request.github_issue_number} creado\n"
                f"📝 {message_text[:100]}{'...' if len(message_text) > 100 else ''}\n\n"
                f"🔗 {request.github_issue_url}\n\n"
                f"⏳ Copilot procesará tu solicitud y recibirás una notificación cuando responda.\n\n"
                f"💡 Usa `/pending` para ver el estado de tus solicitudes.",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text(
                "❌ No se pudo crear la solicitud. Verifica que el GITHUB_PAT tenga permisos suficientes."
            )
    
    async def pending_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /pending command - Show pending Copilot requests."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        # Get pending requests
        pending = self.copilot_bridge.get_user_pending_requests(user_id)
        
        if not pending:
            await update.message.reply_text(
                "📋 **Solicitudes pendientes**\n\n"
                "No tienes solicitudes pendientes a Copilot.\n\n"
                "Usa `/copilot <mensaje>` para enviar una solicitud.",
                parse_mode="Markdown"
            )
            return
        
        message = "📋 **Tus solicitudes pendientes:**\n\n"
        for req in pending:
            message += self.copilot_bridge.format_request_status(req) + "\n\n---\n\n"
        
        await update.message.reply_text(message, parse_mode="Markdown")
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors."""
        logger.error(f"Error: {context.error}", exc_info=context.error)
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ Ocurrió un error procesando tu solicitud. Por favor intenta de nuevo."
            )
    
    def run(self):
        """Start the bot."""
        logger.info(f"Starting ProfeOnline Bot in {self.settings.bot_mode} mode...")
        
        if self.settings.bot_mode == "webhook":
            logger.info(f"Webhook URL: {self.settings.webhook_url}")
            self.app.run_webhook(
                listen="0.0.0.0",
                port=self.settings.webhook_port,
                webhook_url=self.settings.webhook_url
            )
        else:
            logger.info("Starting in polling mode...")
            self.app.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    """Main entry point."""
    try:
        settings = get_settings()
    except Exception as e:
        logger.error(f"Error loading settings: {e}")
        logger.error("Make sure all required environment variables are set.")
        logger.error("See config/.env.example for required variables.")
        sys.exit(1)
    
    # Set log level
    logging.getLogger().setLevel(settings.log_level)
    
    # Create and run bot
    bot = ProfeOnlineBot(settings)
    bot.run()


if __name__ == "__main__":
    main()
