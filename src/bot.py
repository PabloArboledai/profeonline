#!/usr/bin/env python3
"""
ProfeOnline Telegram Bot
Bot de Telegram para recibir comandos y responder mensajes usando IA (SambaNova).
Incluye sistema de planificación y gestión de tareas para GitHub.
"""

import os
import json
import logging
from datetime import datetime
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

# GitHub repository info
GITHUB_REPO_OWNER = "PabloArboledai"
GITHUB_REPO_NAME = "profeonline"

# System prompt para el bot (actualizado para planificación)
SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "Eres un asistente virtual llamado ProfeOnline Bot que ayuda a planificar y gestionar "
        "el desarrollo de software. Respondes en español de manera clara y concisa. "
        "Cuando el usuario describe una idea o funcionalidad, ayudas a estructurar un plan "
        "con pasos claros y concretos. Puedes ayudar a crear issues para GitHub y "
        "coordinar tareas con GitHub Copilot."
    )
}

# System prompt específico para planificación
PLANNING_PROMPT = {
    "role": "system", 
    "content": (
        "Eres un experto en planificación de software. Cuando recibes una idea, debes:\n"
        "1. Analizar la idea y hacer preguntas clarificadoras si es necesario\n"
        "2. Proponer un plan estructurado con pasos numerados\n"
        "3. Identificar tecnologías y dependencias necesarias\n"
        "4. Estimar complejidad (Baja/Media/Alta)\n"
        "5. Sugerir cómo dividir en subtareas\n"
        "Responde en español, sé conciso pero completo."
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

# Sistema de planes y tareas por usuario
user_plans = {}  # {user_id: {"current_plan": {...}, "pending_plans": [...], "approved_plans": [...]}}


def get_user_plans(user_id: int) -> dict:
    """Obtiene o inicializa el sistema de planes para un usuario."""
    if user_id not in user_plans:
        user_plans[user_id] = {
            "current_plan": None,
            "pending_plans": [],
            "approved_plans": []
        }
    return user_plans[user_id]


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
        f"Puedo responder tus preguntas, planificar funcionalidades y "
        f"coordinar tareas con GitHub Copilot.\n\n"
        f"*📋 Comandos de Planificación:*\n"
        f"/plan <idea> - Iniciar planificación de una funcionalidad\n"
        f"/issue <título> - Crear un issue para GitHub\n"
        f"/status - Ver estado de planes pendientes\n"
        f"/approve - Aprobar el plan actual\n\n"
        f"*🤖 Comandos Generales:*\n"
        f"/start - Reinicia la conversación\n"
        f"/help - Muestra la ayuda completa\n"
        f"/clear - Limpia el historial\n\n"
        f"Envíame cualquier mensaje y te responderé con IA. 🤖"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /help."""
    await update.message.reply_text(
        "🤖 *Ayuda del Bot ProfeOnline*\n\n"
        "*📋 Sistema de Planificación:*\n"
        "`/plan <idea>` - Describe tu idea y te ayudo a estructurar un plan\n"
        "`/issue <título>` - Crea un issue para GitHub Copilot\n"
        "`/status` - Muestra planes pendientes y aprobados\n"
        "`/approve` - Aprueba el plan actual para ejecución\n\n"
        "*🔧 Comandos Generales:*\n"
        "`/start` - Reinicia la conversación\n"
        "`/help` - Muestra este mensaje\n"
        "`/clear` - Limpia el historial de conversación\n\n"
        "*💬 Conversación Natural:*\n"
        "Envía cualquier mensaje para conversar conmigo.\n"
        "Puedo ayudarte a refinar ideas antes de crear un plan.\n\n"
        "*🔄 Flujo de Trabajo:*\n"
        "1. Describe tu idea con `/plan`\n"
        "2. Refinamos juntos el plan\n"
        "3. Aprueba con `/approve`\n"
        "4. Se crea issue para @copilot\n"
        "5. Copilot implementa los cambios",
        parse_mode='Markdown'
    )


async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Limpia el historial de conversación."""
    user = update.effective_user
    if user:
        conversation_history[user.id] = get_initial_history()
    
    await update.message.reply_text("🗑️ Historial de conversación limpiado. ¡Empecemos de nuevo!")


async def plan_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /plan - Inicia planificación de una funcionalidad."""
    user = update.effective_user
    if not user:
        return
    
    user_id = user.id
    idea = ' '.join(context.args) if context.args else None
    
    if not idea:
        await update.message.reply_text(
            "📋 *Comando /plan*\n\n"
            "Uso: `/plan <descripción de tu idea>`\n\n"
            "*Ejemplo:*\n"
            "`/plan Agregar autenticación de usuarios con JWT`\n\n"
            "Te ayudaré a estructurar un plan detallado con pasos concretos.",
            parse_mode='Markdown'
        )
        return
    
    await update.message.chat.send_action("typing")
    
    # Usar IA para estructurar el plan
    planning_messages = [
        PLANNING_PROMPT,
        {"role": "user", "content": f"Idea a planificar: {idea}"}
    ]
    
    try:
        if ai_client:
            response = ai_client.chat.completions.create(
                model=SAMBANOVA_MODEL,
                messages=planning_messages,
                max_tokens=1500,
                temperature=0.7
            )
            plan_response = response.choices[0].message.content
        else:
            plan_response = f"Plan básico para: {idea}\n\n1. Análisis de requisitos\n2. Diseño\n3. Implementación\n4. Pruebas"
        
        # Guardar el plan actual
        plans = get_user_plans(user_id)
        plans["current_plan"] = {
            "idea": idea,
            "plan": plan_response,
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        }
        
        await update.message.reply_text(
            f"📋 *Plan Estructurado*\n\n"
            f"*Idea:* {idea}\n\n"
            f"{plan_response}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"✅ Usa `/approve` para aprobar este plan\n"
            f"💬 O envía un mensaje para refinar la idea",
            parse_mode='Markdown'
        )
        
    except Exception as e:
        logger.error(f"Error en planificación: {e}")
        await update.message.reply_text("❌ Error al generar el plan. Intenta de nuevo.")


async def issue_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /issue - Crea un issue para GitHub."""
    user = update.effective_user
    if not user:
        return
    
    user_id = user.id
    title = ' '.join(context.args) if context.args else None
    
    if not title:
        await update.message.reply_text(
            "🎫 *Comando /issue*\n\n"
            "Uso: `/issue <título del issue>`\n\n"
            "*Ejemplo:*\n"
            "`/issue Agregar endpoint de autenticación`\n\n"
            "Se creará un issue en GitHub asignado a @copilot.",
            parse_mode='Markdown'
        )
        return
    
    plans = get_user_plans(user_id)
    current_plan = plans.get("current_plan")
    
    # Construir descripción del issue
    if current_plan:
        description = f"## Descripción\n{current_plan['idea']}\n\n## Plan\n{current_plan['plan']}"
    else:
        description = f"## Descripción\n{title}\n\n## Tareas\n- [ ] Implementar funcionalidad\n- [ ] Agregar tests\n- [ ] Documentar"
    
    # Crear issue formateado (por ahora solo mostramos el formato)
    issue_content = {
        "title": title,
        "body": description,
        "labels": ["enhancement", "copilot"],
        "assignees": ["copilot"]
    }
    
    await update.message.reply_text(
        f"🎫 *Issue Preparado*\n\n"
        f"*Título:* {title}\n\n"
        f"*Repositorio:* {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}\n\n"
        f"*Contenido:*\n```\n{description[:500]}{'...' if len(description) > 500 else ''}\n```\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 Para crear el issue en GitHub:\n"
        f"1. Ve a github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/new\n"
        f"2. Copia el contenido arriba\n"
        f"3. Menciona a @copilot en el issue\n\n"
        f"💡 *Tip:* En el futuro, el bot podrá crear issues automáticamente con GitHub API.",
        parse_mode='Markdown'
    )
    
    # Guardar como plan pendiente
    plans["pending_plans"].append({
        "type": "issue",
        "title": title,
        "content": issue_content,
        "created_at": datetime.now().isoformat()
    })


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /status - Muestra estado de planes."""
    user = update.effective_user
    if not user:
        return
    
    user_id = user.id
    plans = get_user_plans(user_id)
    
    status_text = "📊 *Estado de Planes*\n\n"
    
    # Plan actual
    if plans["current_plan"]:
        current = plans["current_plan"]
        status_text += f"📋 *Plan Actual:*\n"
        status_text += f"   • Idea: {current['idea'][:50]}...\n"
        status_text += f"   • Estado: {current['status']}\n"
        status_text += f"   • Creado: {current['created_at'][:10]}\n\n"
    else:
        status_text += "📋 *Plan Actual:* Ninguno\n\n"
    
    # Planes pendientes
    pending_count = len(plans["pending_plans"])
    status_text += f"⏳ *Pendientes:* {pending_count}\n"
    for i, p in enumerate(plans["pending_plans"][-3:], 1):
        status_text += f"   {i}. {p.get('title', p.get('idea', 'Sin título'))[:40]}...\n"
    
    # Planes aprobados
    approved_count = len(plans["approved_plans"])
    status_text += f"\n✅ *Aprobados:* {approved_count}\n"
    for i, p in enumerate(plans["approved_plans"][-3:], 1):
        status_text += f"   {i}. {p.get('idea', 'Sin título')[:40]}...\n"
    
    status_text += "\n━━━━━━━━━━━━━━━━━━━━\n"
    status_text += "Usa `/plan` para crear un nuevo plan"
    
    await update.message.reply_text(status_text, parse_mode='Markdown')


async def approve_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /approve - Aprueba el plan actual."""
    user = update.effective_user
    if not user:
        return
    
    user_id = user.id
    plans = get_user_plans(user_id)
    
    if not plans["current_plan"]:
        await update.message.reply_text(
            "❌ No hay ningún plan activo para aprobar.\n\n"
            "Usa `/plan <idea>` para crear uno primero.",
            parse_mode='Markdown'
        )
        return
    
    current = plans["current_plan"]
    current["status"] = "approved"
    current["approved_at"] = datetime.now().isoformat()
    
    # Mover a aprobados
    plans["approved_plans"].append(current)
    plans["current_plan"] = None
    
    # Generar contenido del issue
    issue_title = current["idea"][:80]
    issue_body = f"""## 📋 Plan Aprobado

### Idea
{current['idea']}

### Plan de Implementación
{current['plan']}

### Instrucciones para @copilot
Por favor implementa este plan siguiendo los pasos descritos arriba.
Confirma cuando hayas completado los cambios.

---
*Generado automáticamente por ProfeOnline Bot*
*Aprobado: {current['approved_at']}*
"""
    
    await update.message.reply_text(
        f"✅ *Plan Aprobado*\n\n"
        f"El plan ha sido aprobado y está listo para ejecutarse.\n\n"
        f"📝 *Para asignar a Copilot:*\n"
        f"Crea un issue en GitHub con este contenido:\n\n"
        f"*Título:* `{issue_title}`\n\n"
        f"```\n{issue_body[:800]}{'...' if len(issue_body) > 800 else ''}\n```\n\n"
        f"🔗 [Crear Issue](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/new)\n\n"
        f"Cuando crees el issue y menciones a @copilot, él comenzará a trabajar en los cambios.",
        parse_mode='Markdown'
    )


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
    
    # Comandos de planificación (Fase 1)
    application.add_handler(CommandHandler("plan", plan_command))
    application.add_handler(CommandHandler("issue", issue_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("approve", approve_command))

    # Agregar manejador para mensajes de texto
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Iniciar el bot
    logger.info("🚀 Bot iniciado. Presiona Ctrl+C para detener.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
