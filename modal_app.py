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
    "openai>=1.12.0",
    "httpx>=0.25.0"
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
    import httpx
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
    GITHUB_API_URL = "https://api.github.com"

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

    # Initialize AI client and GitHub token
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    sambanova_api_key = os.environ.get('SAMBANOVA_API_KEY')
    github_token = os.environ.get('GITHUB_TOKEN')

    ai_client = None
    if sambanova_api_key:
        ai_client = OpenAI(
            api_key=sambanova_api_key,
            base_url=SAMBANOVA_BASE_URL
        )
        logger.info("✅ SambaNova client configured")
    
    if github_token:
        logger.info("✅ GitHub token configured")

    # Storage
    conversation_history = {}
    user_plans = {}
    created_issues = {}

    # GitHub API Functions
    async def github_create_issue(title, body, labels=None):
        if not github_token:
            return {"error": "GitHub token no configurado", "success": False}
        
        url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues"
        headers = {
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        data = {"title": title, "body": body, "labels": labels or ["enhancement", "copilot"]}
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, headers=headers, json=data, timeout=30.0)
                if response.status_code == 201:
                    issue_data = response.json()
                    return {"success": True, "number": issue_data["number"], "url": issue_data["html_url"], "title": title}
                return {"error": f"Error {response.status_code}", "success": False}
        except Exception as e:
            return {"error": str(e), "success": False}

    async def github_get_issues(state="open"):
        if not github_token:
            return []
        
        url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues"
        headers = {"Authorization": f"token {github_token}", "Accept": "application/vnd.github.v3+json"}
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers, params={"state": state, "per_page": 10}, timeout=30.0)
                return response.json() if response.status_code == 200 else []
        except:
            return []

    async def github_get_activity():
        if not github_token:
            return []
        
        activities = []
        headers = {"Authorization": f"token {github_token}", "Accept": "application/vnd.github.v3+json"}
        
        try:
            async with httpx.AsyncClient() as client:
                # Commits
                response = await client.get(f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/commits", 
                                          headers=headers, params={"per_page": 5}, timeout=30.0)
                if response.status_code == 200:
                    for c in response.json():
                        activities.append({"type": "commit", "sha": c["sha"][:7], "message": c["commit"]["message"].split("\n")[0][:50]})
                
                # PRs
                response = await client.get(f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/pulls",
                                          headers=headers, params={"state": "all", "per_page": 5}, timeout=30.0)
                if response.status_code == 200:
                    for pr in response.json():
                        activities.append({"type": "pr", "number": pr["number"], "title": pr["title"][:40], "state": pr["state"]})
        except:
            pass
        return activities

    async def github_add_comment(issue_number, comment):
        if not github_token:
            return False
        
        url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/{issue_number}/comments"
        headers = {"Authorization": f"token {github_token}", "Accept": "application/vnd.github.v3+json"}
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, headers=headers, json={"body": comment}, timeout=30.0)
                return response.status_code == 201
        except:
            return False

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
            f"<b>📋 Planificación:</b>\n"
            f"/plan - Planificar funcionalidad\n"
            f"/issue - Crear issue en GitHub\n"
            f"/status - Ver planes\n"
            f"/approve - Aprobar plan\n\n"
            f"<b>🔗 GitHub (Fase 2):</b>\n"
            f"/issues - Ver issues abiertos\n"
            f"/activity - Actividad reciente\n"
            f"/comment - Comentar en issue\n\n"
            f"<b>🤖 General:</b>\n"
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
            "*🔗 GitHub (Fase 2):*\n"
            "`/issues` - Ver issues\n"
            "`/activity` - Ver actividad\n"
            "`/comment <#> <texto>` - Comentar\n\n"
            "*🔧 General:*\n"
            "`/start` `/help` `/clear`",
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

    # Phase 2 Commands
    async def issues_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.chat.send_action("typing")
        if not github_token:
            await update.message.reply_text("⚠️ GitHub token no configurado.", parse_mode='Markdown')
            return
        
        issues = await github_get_issues()
        if not issues:
            await update.message.reply_text("📭 No hay issues abiertos.", parse_mode='Markdown')
            return
        
        text = f"🎫 *Issues Abiertos*\n\n"
        for issue in issues[:10]:
            if "pull_request" not in issue:
                text += f"• *#{issue['number']}* {issue['title'][:40]}\n"
        text += f"\n🔗 [Ver todos](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues)"
        await update.message.reply_text(text, parse_mode='Markdown', disable_web_page_preview=True)

    async def activity_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.chat.send_action("typing")
        if not github_token:
            await update.message.reply_text("⚠️ GitHub token no configurado.", parse_mode='Markdown')
            return
        
        activities = await github_get_activity()
        if not activities:
            await update.message.reply_text("📭 No se encontró actividad.", parse_mode='Markdown')
            return
        
        text = f"📊 *Actividad Reciente*\n\n"
        commits = [a for a in activities if a["type"] == "commit"]
        prs = [a for a in activities if a["type"] == "pr"]
        
        if commits:
            text += "*🔨 Commits:*\n"
            for c in commits[:5]:
                text += f"  • `{c['sha']}` {c['message']}\n"
        if prs:
            text += "\n*🔀 PRs:*\n"
            for pr in prs[:5]:
                text += f"  • #{pr['number']} {pr['title']}\n"
        
        await update.message.reply_text(text, parse_mode='Markdown')

    async def comment_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        args = context.args
        if not args or len(args) < 2:
            await update.message.reply_text("💬 Uso: `/comment <#issue> <mensaje>`", parse_mode='Markdown')
            return
        
        try:
            issue_number = int(args[0])
            comment_text = ' '.join(args[1:])
        except ValueError:
            await update.message.reply_text("❌ Número de issue inválido.")
            return
        
        if not github_token:
            await update.message.reply_text("⚠️ GitHub token no configurado.", parse_mode='Markdown')
            return
        
        await update.message.chat.send_action("typing")
        user = update.effective_user
        full_comment = f"{comment_text}\n\n---\n*Desde Telegram por @{user.username or user.first_name}*"
        
        if await github_add_comment(issue_number, full_comment):
            await update.message.reply_text(f"✅ Comentario agregado a #{issue_number}.", parse_mode='Markdown')
        else:
            await update.message.reply_text(f"❌ Error al comentar en #{issue_number}.")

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
    # Phase 2 GitHub Commands
    application.add_handler(CommandHandler("issues", issues_command))
    application.add_handler(CommandHandler("activity", activity_command))
    application.add_handler(CommandHandler("comment", comment_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("🚀 Bot started on Modal!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


@app.local_entrypoint()
def main():
    """Entry point for modal run command."""
    run_bot.remote()
