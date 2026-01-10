#!/usr/bin/env python3
"""
ProfeOnline Telegram Bot
Bot de Telegram para recibir comandos y responder mensajes.
"""

import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Cargar variables de entorno
load_dotenv()

# Constantes
DEFAULT_TOKEN_PLACEHOLDER = 'your_bot_token_here'

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /start."""
    user = update.effective_user
    await update.message.reply_html(
        f"¡Hola {user.mention_html()}! 👋\n\n"
        f"Soy el bot de ProfeOnline. Estoy listo para recibir tus comandos.\n\n"
        f"Comandos disponibles:\n"
        f"/start - Inicia la conversación\n"
        f"/help - Muestra la ayuda\n"
        f"/echo <mensaje> - Repite tu mensaje\n\n"
        f"También puedes enviarme cualquier mensaje y te responderé."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /help."""
    await update.message.reply_text(
        "🤖 *Ayuda del Bot ProfeOnline*\n\n"
        "*Comandos disponibles:*\n"
        "/start - Inicia la conversación\n"
        "/help - Muestra este mensaje de ayuda\n"
        "/echo <mensaje> - El bot repite tu mensaje\n\n"
        "*Mensajes:*\n"
        "Puedes enviar cualquier mensaje de texto y el bot te responderá.",
        parse_mode='Markdown'
    )


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /echo."""
    if context.args:
        message = ' '.join(context.args)
        await update.message.reply_text(f"📢 Echo: {message}")
    else:
        await update.message.reply_text("⚠️ Uso: /echo <tu mensaje>")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja mensajes de texto regulares."""
    if not update.message or not update.message.text:
        return
    
    user_message = update.message.text
    user = update.effective_user
    user_identifier = user.username or user.first_name or str(user.id) if user else "Unknown"
    
    logger.info(f"Mensaje recibido de {user_identifier}: {user_message}")
    
    # Respuesta básica - aquí puedes agregar lógica más compleja
    response = f"✅ Recibí tu mensaje: \"{user_message}\"\n\n¿En qué más te puedo ayudar?"
    
    await update.message.reply_text(response)


def main() -> None:
    """Función principal para ejecutar el bot."""
    # Obtener el token del bot desde las variables de entorno
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token or token == DEFAULT_TOKEN_PLACEHOLDER:
        logger.error("❌ Error: No se encontró el token del bot.")
        logger.error("Por favor, configura la variable de entorno TELEGRAM_BOT_TOKEN")
        logger.error("o crea un archivo .env con tu token.")
        logger.error("\nPasos para obtener tu token:")
        logger.error("1. Abre Telegram y busca @BotFather")
        logger.error("2. Envía /newbot y sigue las instrucciones")
        logger.error("3. Copia el token que te proporcione")
        logger.error("4. Crea un archivo .env con: TELEGRAM_BOT_TOKEN=tu_token_aquí")
        return

    # Crear la aplicación del bot
    application = Application.builder().token(token).build()

    # Agregar manejadores de comandos
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("echo", echo))

    # Agregar manejador para mensajes de texto
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Iniciar el bot
    logger.info("🚀 Bot iniciado. Presiona Ctrl+C para detener.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
