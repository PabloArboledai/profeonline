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
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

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
        
        # NEW: Phase 2 Commands
        self.app.add_handler(CommandHandler("status_issue", self.status_issue_command))
        self.app.add_handler(CommandHandler("cancel", self.cancel_command))
        self.app.add_handler(CommandHandler("history", self.history_command))
        self.app.add_handler(CommandHandler("code", self.code_command))
        
        # Callback query handler for inline buttons
        self.app.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Message handler for direct chat
        self.app.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            self.handle_message
        ))
        
        # Document handler for code files
        self.app.add_handler(MessageHandler(
            filters.Document.ALL,
            self.handle_document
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
• `/status_issue <#>` - Ver estado de una solicitud
• `/cancel <#>` - Cancelar una solicitud pendiente
• `/history` - Ver historial de todas tus solicitudes
• `/code <instrucción>` - Enviar código con tu solicitud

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

📝 **Tips:**
• Usa `/copilot` para comunicarte con GitHub Copilot
• Envía archivos de código junto con `/code` para revisiones
• Los botones inline te permiten interactuar rápidamente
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
            # Create inline keyboard with actions
            keyboard = [
                [InlineKeyboardButton("📊 Ver Estado", callback_data=f"status_{request.github_issue_number}")],
                [InlineKeyboardButton("🔗 Ver en GitHub", url=request.github_issue_url)]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"✅ **Solicitud enviada a Copilot**\n\n"
                f"📋 Issue #{request.github_issue_number} creado\n"
                f"📝 {message_text[:100]}{'...' if len(message_text) > 100 else ''}\n\n"
                f"🔗 {request.github_issue_url}\n\n"
                f"⏳ Copilot procesará tu solicitud y recibirás una notificación cuando responda.\n\n"
                f"💡 Usa los botones para ver el estado o `/pending` para ver todas tus solicitudes.",
                parse_mode="Markdown",
                reply_markup=reply_markup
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
        keyboard = []
        
        for req in pending:
            message += self.copilot_bridge.format_request_status(req) + "\n\n---\n\n"
            # Add inline buttons for each request
            keyboard.append([
                InlineKeyboardButton(f"📊 Estado #{req.github_issue_number}", callback_data=f"status_{req.github_issue_number}"),
                InlineKeyboardButton(f"❌ Cancelar #{req.github_issue_number}", callback_data=f"cancel_{req.github_issue_number}")
            ])
        
        keyboard.append([InlineKeyboardButton("📜 Ver Historial Completo", callback_data="history")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, parse_mode="Markdown", reply_markup=reply_markup)
    
    async def status_issue_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status_issue command - Show status of a specific Copilot request."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        # Get issue number from args
        if not context.args:
            await update.message.reply_text(
                "📊 **Comando /status_issue**\n\n"
                "Muestra el estado detallado de una solicitud.\n\n"
                "**Uso:** `/status_issue <número>`\n\n"
                "**Ejemplo:** `/status_issue 42`",
                parse_mode="Markdown"
            )
            return
        
        try:
            issue_number = int(context.args[0].replace("#", ""))
        except ValueError:
            await update.message.reply_text("❌ Número de issue inválido. Usa un número entero.")
            return
        
        # Get request details
        request = self.copilot_bridge.get_request_details(issue_number, user_id)
        
        if not request:
            await update.message.reply_text(
                f"❌ No se encontró la solicitud #{issue_number} o no tienes acceso a ella."
            )
            return
        
        # Create inline keyboard for actions
        keyboard = [
            [InlineKeyboardButton("🔄 Actualizar", callback_data=f"refresh_{issue_number}")],
            [InlineKeyboardButton("🔗 Ver en GitHub", url=request.github_issue_url)]
        ]
        if request.status == "pending":
            keyboard.append([InlineKeyboardButton("❌ Cancelar Solicitud", callback_data=f"cancel_{issue_number}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = self.copilot_bridge.format_detailed_request(request)
        await update.message.reply_text(message, parse_mode="Markdown", reply_markup=reply_markup)
    
    async def cancel_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /cancel command - Cancel a pending Copilot request."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        # Get issue number from args
        if not context.args:
            await update.message.reply_text(
                "❌ **Comando /cancel**\n\n"
                "Cancela una solicitud pendiente a Copilot.\n\n"
                "**Uso:** `/cancel <número>`\n\n"
                "**Ejemplo:** `/cancel 42`",
                parse_mode="Markdown"
            )
            return
        
        try:
            issue_number = int(context.args[0].replace("#", ""))
        except ValueError:
            await update.message.reply_text("❌ Número de issue inválido.")
            return
        
        # Cancel the request
        success, message = self.copilot_bridge.cancel_request(issue_number, user_id)
        
        if success:
            await update.message.reply_text(f"✅ {message}\n\nIssue #{issue_number} cerrado.")
        else:
            await update.message.reply_text(f"❌ {message}")
    
    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /history command - Show history of all Copilot requests."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        # Get all requests for user
        requests = self.copilot_bridge.get_all_user_requests(user_id, limit=10)
        
        if not requests:
            await update.message.reply_text(
                "📜 **Historial de solicitudes**\n\n"
                "No tienes solicitudes registradas.\n\n"
                "Usa `/copilot <mensaje>` para crear tu primera solicitud.",
                parse_mode="Markdown"
            )
            return
        
        status_emoji = {
            "pending": "⏳",
            "responded": "✅",
            "closed": "🔒",
            "cancelled": "❌"
        }
        
        message = "📜 **Historial de solicitudes (últimas 10):**\n\n"
        keyboard = []
        
        for req in requests:
            emoji = status_emoji.get(req.status, "❓")
            message += (
                f"{emoji} **#{req.github_issue_number}** - {req.status.upper()}\n"
                f"   📝 {req.request_message[:40]}{'...' if len(req.request_message) > 40 else ''}\n"
                f"   📅 {req.created_at[:10]}\n\n"
            )
            keyboard.append([
                InlineKeyboardButton(f"📊 #{req.github_issue_number}", callback_data=f"status_{req.github_issue_number}")
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(message, parse_mode="Markdown", reply_markup=reply_markup)
    
    async def code_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /code command - Send code to Copilot for review/modification."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await update.message.reply_text("❌ No estás autorizado para usar este bot.")
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        # Check if there's a message
        message_text = " ".join(context.args) if context.args else ""
        
        if not message_text:
            await update.message.reply_text(
                "💻 **Comando /code**\n\n"
                "Envía código a Copilot para revisión o modificación.\n\n"
                "**Uso:**\n"
                "1. `/code <instrucción>` y luego envía un archivo\n"
                "2. `/code <instrucción>\\n```código````\n\n"
                "**Ejemplos:**\n"
                "• `/code Revisa este código y sugiere mejoras`\n"
                "• `/code Agrega manejo de errores a esta función`\n"
                "• `/code Convierte esto a TypeScript`\n\n"
                "💡 **Tip:** Después de enviar este comando, puedes adjuntar un archivo de código.",
                parse_mode="Markdown"
            )
            return
        
        # Store the instruction for when file is received
        context.user_data['pending_code_instruction'] = message_text
        
        # Check if code is included in the message (using ```)
        if "```" in message_text:
            # Extract code block
            parts = message_text.split("```")
            if len(parts) >= 3:
                instruction = parts[0].strip()
                code = parts[1].strip()
                
                # Create the request with code
                full_message = f"{instruction}\n\n**Código:**\n```\n{code}\n```"
                
                await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
                
                user = update.effective_user
                request = self.copilot_bridge.create_copilot_request(
                    telegram_user_id=user.id,
                    telegram_chat_id=update.effective_chat.id,
                    telegram_username=user.username or str(user.id),
                    message=full_message
                )
                
                if request:
                    keyboard = [
                        [InlineKeyboardButton("📊 Ver Estado", callback_data=f"status_{request.github_issue_number}")],
                        [InlineKeyboardButton("🔗 Ver en GitHub", url=request.github_issue_url)]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    
                    await update.message.reply_text(
                        f"✅ **Código enviado a Copilot**\n\n"
                        f"📋 Issue #{request.github_issue_number} creado\n"
                        f"📝 {instruction[:80]}{'...' if len(instruction) > 80 else ''}\n\n"
                        f"⏳ Copilot procesará tu solicitud.",
                        parse_mode="Markdown",
                        reply_markup=reply_markup
                    )
                    # Clear pending instruction
                    context.user_data.pop('pending_code_instruction', None)
                else:
                    await update.message.reply_text("❌ No se pudo crear la solicitud.")
                return
        
        # If no code block, wait for file
        await update.message.reply_text(
            f"📝 **Instrucción guardada:**\n{message_text[:100]}...\n\n"
            f"📎 Ahora envía el archivo de código que quieres que Copilot revise.\n\n"
            f"_O incluye el código directamente con:_\n"
            f"`/code {message_text[:30]}... \\`\\`\\`tu código aquí\\`\\`\\``",
            parse_mode="Markdown"
        )
    
    async def handle_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle document uploads (code files)."""
        user_id = update.effective_user.id
        
        if not self.authenticator.is_authorized(user_id):
            return
        
        if not self.copilot_bridge:
            await update.message.reply_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        # Check if there's a pending code instruction
        pending_instruction = context.user_data.get('pending_code_instruction')
        
        document = update.message.document
        file_name = document.file_name or "file"
        
        # Download the file
        try:
            file = await context.bot.get_file(document.file_id)
            file_content = await file.download_as_bytearray()
            code_content = file_content.decode('utf-8', errors='replace')
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            await update.message.reply_text("❌ No se pudo leer el archivo.")
            return
        
        # Limit code size
        if len(code_content) > 10000:
            code_content = code_content[:10000] + "\n... (truncado)"
        
        # Create the instruction
        if pending_instruction:
            instruction = pending_instruction
            context.user_data.pop('pending_code_instruction', None)
        else:
            instruction = f"Revisa el siguiente archivo: {file_name}"
        
        full_message = f"{instruction}\n\n**Archivo:** `{file_name}`\n\n```\n{code_content}\n```"
        
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        user = update.effective_user
        request = self.copilot_bridge.create_copilot_request(
            telegram_user_id=user.id,
            telegram_chat_id=update.effective_chat.id,
            telegram_username=user.username or str(user.id),
            message=full_message
        )
        
        if request:
            keyboard = [
                [InlineKeyboardButton("📊 Ver Estado", callback_data=f"status_{request.github_issue_number}")],
                [InlineKeyboardButton("🔗 Ver en GitHub", url=request.github_issue_url)]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"✅ **Archivo enviado a Copilot**\n\n"
                f"📋 Issue #{request.github_issue_number} creado\n"
                f"📁 Archivo: `{file_name}`\n"
                f"📝 {instruction[:80]}{'...' if len(instruction) > 80 else ''}\n\n"
                f"⏳ Copilot procesará tu solicitud.",
                parse_mode="Markdown",
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text("❌ No se pudo crear la solicitud.")
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard callbacks."""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        
        if not self.authenticator.is_authorized(user_id):
            await query.edit_message_text("❌ No estás autorizado.")
            return
        
        if not self.copilot_bridge:
            await query.edit_message_text("⚠️ El puente con Copilot no está configurado.")
            return
        
        data = query.data
        
        # Handle status request
        if data.startswith("status_"):
            issue_number = int(data.replace("status_", ""))
            request = self.copilot_bridge.get_request_details(issue_number, user_id)
            
            if not request:
                await query.edit_message_text(f"❌ No se encontró la solicitud #{issue_number}.")
                return
            
            keyboard = [
                [InlineKeyboardButton("🔄 Actualizar", callback_data=f"refresh_{issue_number}")],
                [InlineKeyboardButton("🔗 Ver en GitHub", url=request.github_issue_url)]
            ]
            if request.status == "pending":
                keyboard.append([InlineKeyboardButton("❌ Cancelar", callback_data=f"cancel_{issue_number}")])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            message = self.copilot_bridge.format_detailed_request(request)
            await query.edit_message_text(message, parse_mode="Markdown", reply_markup=reply_markup)
        
        # Handle refresh request
        elif data.startswith("refresh_"):
            issue_number = int(data.replace("refresh_", ""))
            request = self.copilot_bridge.get_request_details(issue_number, user_id)
            
            if not request:
                await query.edit_message_text(f"❌ No se encontró la solicitud #{issue_number}.")
                return
            
            keyboard = [
                [InlineKeyboardButton("🔄 Actualizar", callback_data=f"refresh_{issue_number}")],
                [InlineKeyboardButton("🔗 Ver en GitHub", url=request.github_issue_url)]
            ]
            if request.status == "pending":
                keyboard.append([InlineKeyboardButton("❌ Cancelar", callback_data=f"cancel_{issue_number}")])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            message = self.copilot_bridge.format_detailed_request(request) + "\n\n_Actualizado_"
            await query.edit_message_text(message, parse_mode="Markdown", reply_markup=reply_markup)
        
        # Handle cancel request
        elif data.startswith("cancel_"):
            issue_number = int(data.replace("cancel_", ""))
            success, message = self.copilot_bridge.cancel_request(issue_number, user_id)
            
            if success:
                await query.edit_message_text(f"✅ {message}\n\nIssue #{issue_number} cerrado.")
            else:
                await query.edit_message_text(f"❌ {message}")
        
        # Handle history request
        elif data == "history":
            requests = self.copilot_bridge.get_all_user_requests(user_id, limit=10)
            
            if not requests:
                await query.edit_message_text("📜 No tienes solicitudes registradas.")
                return
            
            status_emoji = {
                "pending": "⏳",
                "responded": "✅",
                "closed": "🔒",
                "cancelled": "❌"
            }
            
            message = "📜 **Historial de solicitudes:**\n\n"
            keyboard = []
            
            for req in requests:
                emoji = status_emoji.get(req.status, "❓")
                message += (
                    f"{emoji} **#{req.github_issue_number}** - {req.status.upper()}\n"
                    f"   📝 {req.request_message[:40]}...\n\n"
                )
                keyboard.append([
                    InlineKeyboardButton(f"📊 #{req.github_issue_number}", callback_data=f"status_{req.github_issue_number}")
                ])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(message, parse_mode="Markdown", reply_markup=reply_markup)
    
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
