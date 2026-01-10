#!/usr/bin/env python3
"""
ProfeOnline Telegram Bot
Bot de Telegram para recibir comandos y responder mensajes usando IA (SambaNova).
"""

import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Cargar variables de entorno
load_dotenv()

# Constantes
DEFAULT_TOKEN_PLACEHOLDER = 'your_bot_token_here'
DEFAULT_API_KEY_PLACEHOLDER = 'your_api_key_here'
MAX_CONVERSATION_HISTORY = 20
MAX_USERS_IN_MEMORY = 1000

# SambaNova API configuration
SAMBANOVA_BASE_URL = "https://api.sambanova.ai/v1/"
SAMBANOVA_MODEL = "Meta-Llama-3.3-70B-Instruct"

# System prompt para el bot
SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "Eres un asistente virtual amigable y útil llamado ProfeOnline Bot. "
        "Respondes en español de manera clara y concisa. "
        "Ayudas con cualquier pregunta o tarea que el usuario necesite."
    )
}

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Cliente de SambaNova (compatible con OpenAI)
ai_client = None

# Historial de conversaciones por usuario
conversation_history = {}


def get_initial_history():
    """Retorna el historial inicial con el system prompt."""
    return [SYSTEM_PROMPT.copy()]


def cleanup_old_users():
    """Limpia usuarios antiguos si se excede el límite de memoria."""
    global conversation_history
    if len(conversation_history) > MAX_USERS_IN_MEMORY:
        # Mantener solo la mitad de usuarios más recientes
        users_to_keep = list(conversation_history.keys())[-MAX_USERS_IN_MEMORY // 2:]
        conversation_history = {k: conversation_history[k] for k in users_to_keep}
        logger.info(f"Limpieza de memoria: {len(users_to_keep)} usuarios mantenidos")


async def get_ai_response(user_id: int, user_message: str) -> str:
    """Obtiene una respuesta de la IA usando SambaNova."""
    global ai_client
    
    if not ai_client:
        return "⚠️ El servicio de IA no está configurado. Contacta al administrador."
    
    # Limpiar usuarios antiguos si es necesario
    cleanup_old_users()
    
    # Inicializar historial si no existe
    if user_id not in conversation_history:
        conversation_history[user_id] = get_initial_history()
    
    # Agregar mensaje del usuario al historial
    conversation_history[user_id].append({
        "role": "user",
        "content": user_message
    })
    
    # Mantener solo los últimos mensajes para no exceder límites (preservando system prompt)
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
        
        # Agregar respuesta al historial
        conversation_history[user_id].append({
            "role": "assistant",
            "content": ai_response
        })
        
        return ai_response
        
    except Exception as e:
        logger.error(f"Error al obtener respuesta de SambaNova: {e}")
        return f"❌ Error al procesar tu mensaje. Por favor, intenta de nuevo."


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /start."""
    user = update.effective_user
    
    # Reiniciar historial de conversación con el system prompt
    if user:
        conversation_history[user.id] = get_initial_history()
    
    await update.message.reply_html(
        f"¡Hola {user.mention_html()}! 👋\n\n"
        f"Soy el bot de ProfeOnline con IA integrada. "
        f"Puedo responder tus preguntas y ayudarte con lo que necesites.\n\n"
        f"Comandos disponibles:\n"
        f"/start - Reinicia la conversación\n"
        f"/help - Muestra la ayuda\n"
        f"/clear - Limpia el historial de conversación\n\n"
        f"Envíame cualquier mensaje y te responderé con IA. 🤖"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /help."""
    await update.message.reply_text(
        "🤖 *Ayuda del Bot ProfeOnline*\n\n"
        "*Comandos disponibles:*\n"
        "/start - Reinicia la conversación\n"
        "/help - Muestra este mensaje de ayuda\n"
        "/clear - Limpia el historial de conversación\n\n"
        "*Mensajes:*\n"
        "Envía cualquier mensaje de texto y te responderé usando inteligencia artificial.\n\n"
        "*Características:*\n"
        "• Respuestas inteligentes con IA\n"
        "• Memoria de conversación\n"
        "• Respuestas en español",
        parse_mode='Markdown'
    )


async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Limpia el historial de conversación."""
    user = update.effective_user
    if user:
        conversation_history[user.id] = get_initial_history()
    
    await update.message.reply_text("🗑️ Historial de conversación limpiado. ¡Empecemos de nuevo!")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja mensajes de texto regulares con respuestas de IA."""
    if not update.message or not update.message.text:
        return
    
    user_message = update.message.text
    user = update.effective_user
    user_identifier = user.username or user.first_name or str(user.id) if user else "Unknown"
    user_id = user.id if user else 0
    
    logger.info(f"Mensaje recibido de {user_identifier}: {user_message}")
    
    # Mostrar indicador de "escribiendo..."
    await update.message.chat.send_action("typing")
    
    # Obtener respuesta de la IA
    response = await get_ai_response(user_id, user_message)
    
    await update.message.reply_text(response)


def main() -> None:
    """Función principal para ejecutar el bot."""
    global ai_client
    
    # Obtener el token del bot desde las variables de entorno
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    sambanova_api_key = os.getenv('SAMBANOVA_API_KEY')
    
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
    
    # Configurar cliente de SambaNova (compatible con OpenAI)
    if sambanova_api_key and sambanova_api_key != DEFAULT_API_KEY_PLACEHOLDER:
        ai_client = OpenAI(
            api_key=sambanova_api_key,
            base_url=SAMBANOVA_BASE_URL
        )
        logger.info("✅ Cliente de SambaNova configurado correctamente.")
    else:
        logger.warning("⚠️ SambaNova API key no configurada. El bot funcionará sin IA.")

    # Crear la aplicación del bot
    application = Application.builder().token(token).build()

    # Agregar manejadores de comandos
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("clear", clear_history))

    # Agregar manejador para mensajes de texto
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Iniciar el bot
    logger.info("🚀 Bot iniciado. Presiona Ctrl+C para detener.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
