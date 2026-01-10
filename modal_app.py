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
    "openai>=1.12.0"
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
    from datetime import datetime
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    from openai import OpenAI

    # Constants
    MAX_CONVERSATION_HISTORY = 20
    MAX_USERS_IN_MEMORY = 1000
    SAMBANOVA_BASE_URL = "https://api.sambanova.ai/v1/"
    SAMBANOVA_MODEL = "Meta-Llama-3.3-70B-Instruct"
    GITHUB_REPO_OWNER = "PabloArboledai"
    GITHUB_REPO_NAME = "profeonline"

    SYSTEM_PROMPT = {
        "role": "system",
        "content": (
            "Eres un asistente virtual llamado ProfeOnline Bot que ayuda a planificar y gestionar "
            "el desarrollo de software. Respondes en español de manera clara y concisa."
        )
    }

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

    # Storage
    conversation_history = {}
    user_plans = {}

    def get_initial_history():
        return [SYSTEM_PROMPT.copy()]

    def get_user_plans(user_id):
        if user_id not in user_plans:
            user_plans[user_id] = {
                "current_plan": None,
                "pending_plans": [],
                "approved_plans": []
            }
        return user_plans[user_id]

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
            f"*📋 Planificación:*\n"
            f"/plan <idea> - Planificar funcionalidad\n"
            f"/issue <título> - Crear issue\n"
            f"/status - Ver planes\n"
            f"/approve - Aprobar plan\n\n"
            f"*🤖 General:*\n"
            f"/start /help /clear\n\n"
            f"Envíame cualquier mensaje 🤖"
        )

    async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🤖 *Ayuda del Bot*\n\n"
            "*📋 Planificación:*\n"
            "`/plan <idea>` - Planificar\n"
            "`/issue <título>` - Crear issue\n"
            "`/status` - Ver estado\n"
            "`/approve` - Aprobar plan\n\n"
            "*🔧 General:*\n"
            "`/start` `/help` `/clear`\n\n"
            "Envía mensajes para conversar.",
            parse_mode='Markdown'
        )

    async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user:
            conversation_history[user.id] = get_initial_history()
        await update.message.reply_text("🗑️ Historial limpiado!")

    async def plan_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            return
        
        idea = ' '.join(context.args) if context.args else None
        
        if not idea:
            await update.message.reply_text(
                "📋 Uso: `/plan <tu idea>`\n"
                "Ejemplo: `/plan Agregar autenticación JWT`",
                parse_mode='Markdown'
            )
            return
        
        await update.message.chat.send_action("typing")
        
        try:
            if ai_client:
                response = ai_client.chat.completions.create(
                    model=SAMBANOVA_MODEL,
                    messages=[PLANNING_PROMPT, {"role": "user", "content": f"Idea: {idea}"}],
                    max_tokens=1500,
                    temperature=0.7
                )
                plan_response = response.choices[0].message.content
            else:
                plan_response = f"Plan para: {idea}\n1. Análisis\n2. Diseño\n3. Implementación\n4. Pruebas"
            
            plans = get_user_plans(user.id)
            plans["current_plan"] = {
                "idea": idea,
                "plan": plan_response,
                "created_at": datetime.now().isoformat(),
                "status": "pending"
            }
            
            await update.message.reply_text(
                f"📋 *Plan*\n\n*Idea:* {idea}\n\n{plan_response}\n\n"
                f"✅ `/approve` para aprobar",
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Error: {e}")
            await update.message.reply_text("❌ Error al generar plan.")

    async def issue_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            return
        
        title = ' '.join(context.args) if context.args else None
        
        if not title:
            await update.message.reply_text(
                "🎫 Uso: `/issue <título>`",
                parse_mode='Markdown'
            )
            return
        
        plans = get_user_plans(user.id)
        current = plans.get("current_plan")
        
        desc = current['plan'] if current else "Implementar funcionalidad"
        
        await update.message.reply_text(
            f"🎫 *Issue Preparado*\n\n"
            f"*Título:* {title}\n"
            f"*Repo:* {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}\n\n"
            f"📝 Crea el issue en GitHub y menciona @copilot",
            parse_mode='Markdown'
        )

    async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            return
        
        plans = get_user_plans(user.id)
        
        text = "📊 *Estado*\n\n"
        
        if plans["current_plan"]:
            text += f"📋 *Actual:* {plans['current_plan']['idea'][:50]}...\n\n"
        else:
            text += "📋 *Actual:* Ninguno\n\n"
        
        text += f"⏳ *Pendientes:* {len(plans['pending_plans'])}\n"
        text += f"✅ *Aprobados:* {len(plans['approved_plans'])}"
        
        await update.message.reply_text(text, parse_mode='Markdown')

    async def approve_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user:
            return
        
        plans = get_user_plans(user.id)
        
        if not plans["current_plan"]:
            await update.message.reply_text(
                "❌ No hay plan para aprobar.\nUsa `/plan <idea>` primero.",
                parse_mode='Markdown'
            )
            return
        
        current = plans["current_plan"]
        current["status"] = "approved"
        current["approved_at"] = datetime.now().isoformat()
        
        plans["approved_plans"].append(current)
        plans["current_plan"] = None
        
        await update.message.reply_text(
            f"✅ *Plan Aprobado*\n\n"
            f"Crea un issue en GitHub con el plan y menciona @copilot.\n\n"
            f"🔗 github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/new",
            parse_mode='Markdown'
        )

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
    application.add_handler(CommandHandler("plan", plan_command))
    application.add_handler(CommandHandler("issue", issue_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("approve", approve_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("🚀 Bot started on Modal!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


@app.local_entrypoint()
def main():
    """Entry point for modal run command."""
    run_bot.remote()
