"""
Modal.com deployment for ProfeOnline Telegram Bot
Run with: modal run modal_app.py
Deploy with: modal deploy modal_app.py
"""

import modal

# Create the Modal app
app = modal.App("profeonline-telegram-bot")

# Define the image with dependencies
image = modal.Image.debian_slim(python_version="3.11").pip_install(
    "python-telegram-bot==21.0.1",
    "python-dotenv==1.0.0",
    "openai==1.12.0"
)


@app.function(
    image=image,
    secrets=[
        modal.Secret.from_name("telegram-bot-secrets")
    ],
    timeout=86400,  # 24 hours
    allow_concurrent_inputs=100,
)
def run_bot():
    """Run the Telegram bot with polling."""
    import os
    import logging
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    from openai import OpenAI

    # Constants
    MAX_CONVERSATION_HISTORY = 20
    MAX_USERS_IN_MEMORY = 1000
    SAMBANOVA_BASE_URL = "https://api.sambanova.ai/v1/"
    SAMBANOVA_MODEL = "Meta-Llama-3.3-70B-Instruct"

    SYSTEM_PROMPT = {
        "role": "system",
        "content": (
            "Eres un asistente virtual amigable y útil llamado ProfeOnline Bot. "
            "Respondes en español de manera clara y concisa. "
            "Ayudas con cualquier pregunta o tarea que el usuario necesite."
        )
    }

    # Logging
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    logger = logging.getLogger(__name__)

    # Initialize AI client
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    sambanova_api_key = os.environ.get('SAMBANOVA_API_KEY')

    ai_client = None
    if sambanova_api_key:
        ai_client = OpenAI(
            api_key=sambanova_api_key,
            base_url=SAMBANOVA_BASE_URL
        )
        logger.info("✅ SambaNova client configured")

    # Conversation history
    conversation_history = {}

    def get_initial_history():
        return [SYSTEM_PROMPT.copy()]

    def cleanup_old_users():
        nonlocal conversation_history
        if len(conversation_history) > MAX_USERS_IN_MEMORY:
            users_to_keep = list(conversation_history.keys())[-MAX_USERS_IN_MEMORY // 2:]
            conversation_history = {k: conversation_history[k] for k in users_to_keep}

    async def get_ai_response(user_id: int, user_message: str) -> str:
        if not ai_client:
            return "⚠️ El servicio de IA no está configurado."

        cleanup_old_users()

        if user_id not in conversation_history:
            conversation_history[user_id] = get_initial_history()

        conversation_history[user_id].append({
            "role": "user",
            "content": user_message
        })

        if len(conversation_history[user_id]) > MAX_CONVERSATION_HISTORY + 1:
            conversation_history[user_id] = [conversation_history[user_id][0]] + conversation_history[user_id][-MAX_CONVERSATION_HISTORY:]

        try:
            response = ai_client.chat.completions.create(
                model=SAMBANOVA_MODEL,
                messages=conversation_history[user_id],
                max_tokens=1000,
                temperature=0.7
            )

            ai_response = response.choices[0].message.content

            conversation_history[user_id].append({
                "role": "assistant",
                "content": ai_response
            })

            return ai_response

        except Exception as e:
            logger.error(f"Error: {e}")
            return "❌ Error al procesar tu mensaje."

    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user:
            conversation_history[user.id] = get_initial_history()

        await update.message.reply_html(
            f"¡Hola {user.mention_html()}! 👋\n\n"
            f"Soy el bot de ProfeOnline con IA (SambaNova).\n\n"
            f"Comandos:\n"
            f"/start - Reinicia\n"
            f"/help - Ayuda\n"
            f"/clear - Limpia historial\n\n"
            f"Envíame cualquier mensaje 🤖"
        )

    async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🤖 *Ayuda*\n\n"
            "/start - Reinicia\n"
            "/help - Ayuda\n"
            "/clear - Limpia historial\n\n"
            "Envía cualquier mensaje para respuesta IA.",
            parse_mode='Markdown'
        )

    async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user:
            conversation_history[user.id] = get_initial_history()
        await update.message.reply_text("🗑️ Historial limpiado!")

    async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.message or not update.message.text:
            return

        user = update.effective_user
        user_id = user.id if user else 0

        await update.message.chat.send_action("typing")
        response = await get_ai_response(user_id, update.message.text)
        await update.message.reply_text(response)

    # Build and run the application
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("clear", clear_history))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("🚀 Bot started on Modal!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


@app.local_entrypoint()
def main():
    """Entry point for modal run command."""
    run_bot.remote()
