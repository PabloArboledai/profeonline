#!/usr/bin/env python3
"""
ProfeOnline Telegram Bot
Bot de Telegram para recibir comandos y responder mensajes usando IA (SambaNova).
Incluye sistema de planificación, gestión de tareas y integración con GitHub API.
"""

import os
import json
import logging
import httpx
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
GITHUB_API_URL = "https://api.github.com"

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

# GitHub token (se configura en main)
github_token = None

# Historial de conversaciones por usuario
conversation_history = {}

# Sistema de planes y tareas por usuario
user_plans = {}  # {user_id: {"current_plan": {...}, "pending_plans": [...], "approved_plans": [...]}}

# Issues creados (para tracking)
created_issues = {}  # {issue_number: {"user_id": ..., "title": ..., "status": ...}}


def get_user_plans(user_id: int) -> dict:
    """Obtiene o inicializa el sistema de planes para un usuario."""
    if user_id not in user_plans:
        user_plans[user_id] = {
            "current_plan": None,
            "pending_plans": [],
            "approved_plans": []
        }
    return user_plans[user_id]


# ==================== GitHub API Functions (Phase 2) ====================

async def github_create_issue(title: str, body: str, labels: list = None) -> dict:
    """Crea un issue en GitHub usando la API REST."""
    global github_token
    
    if not github_token:
        return {"error": "GitHub token no configurado", "success": False}
    
    url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues"
    
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    
    data = {
        "title": title,
        "body": body,
        "labels": labels or ["enhancement", "copilot"]
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=data, timeout=30.0)
            
            if response.status_code == 201:
                issue_data = response.json()
                logger.info(f"Issue #{issue_data['number']} creado: {title}")
                return {
                    "success": True,
                    "number": issue_data["number"],
                    "url": issue_data["html_url"],
                    "title": title
                }
            else:
                logger.error(f"Error creando issue: {response.status_code} - {response.text}")
                return {"error": f"Error {response.status_code}: {response.text}", "success": False}
                
    except Exception as e:
        logger.error(f"Excepción creando issue: {e}")
        return {"error": str(e), "success": False}


async def github_get_issues(state: str = "open", labels: str = None) -> list:
    """Obtiene issues del repositorio."""
    global github_token
    
    if not github_token:
        return []
    
    url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues"
    
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    params = {"state": state, "per_page": 10}
    if labels:
        params["labels"] = labels
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params, timeout=30.0)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Error obteniendo issues: {response.status_code}")
                return []
                
    except Exception as e:
        logger.error(f"Excepción obteniendo issues: {e}")
        return []


async def github_add_comment(issue_number: int, comment: str) -> bool:
    """Agrega un comentario a un issue."""
    global github_token
    
    if not github_token:
        return False
    
    url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/{issue_number}/comments"
    
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    data = {"body": comment}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=data, timeout=30.0)
            return response.status_code == 201
            
    except Exception as e:
        logger.error(f"Error agregando comentario: {e}")
        return False


async def github_get_recent_activity() -> list:
    """Obtiene actividad reciente del repositorio (commits, PRs)."""
    global github_token
    
    if not github_token:
        return []
    
    activities = []
    
    # Obtener commits recientes
    commits_url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/commits"
    
    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            # Commits
            response = await client.get(commits_url, headers=headers, params={"per_page": 5}, timeout=30.0)
            if response.status_code == 200:
                for commit in response.json():
                    activities.append({
                        "type": "commit",
                        "sha": commit["sha"][:7],
                        "message": commit["commit"]["message"].split("\n")[0][:60],
                        "author": commit["commit"]["author"]["name"],
                        "date": commit["commit"]["author"]["date"]
                    })
            
            # PRs recientes
            prs_url = f"{GITHUB_API_URL}/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/pulls"
            response = await client.get(prs_url, headers=headers, params={"state": "all", "per_page": 5}, timeout=30.0)
            if response.status_code == 200:
                for pr in response.json():
                    activities.append({
                        "type": "pr",
                        "number": pr["number"],
                        "title": pr["title"][:50],
                        "state": pr["state"],
                        "author": pr["user"]["login"]
                    })
                    
    except Exception as e:
        logger.error(f"Error obteniendo actividad: {e}")
    
    return activities


# ==================== End GitHub API Functions ====================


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
        f"<b>📋 Planificación:</b>\n"
        f"/plan &lt;idea&gt; - Planificar funcionalidad\n"
        f"/issue &lt;título&gt; - Crear issue en GitHub\n"
        f"/status - Ver planes pendientes\n"
        f"/approve - Aprobar plan actual\n\n"
        f"<b>🔗 GitHub (Fase 2):</b>\n"
        f"/issues - Ver issues abiertos\n"
        f"/activity - Actividad reciente del repo\n"
        f"/comment &lt;#&gt; &lt;texto&gt; - Comentar en issue\n\n"
        f"<b>🤖 General:</b>\n"
        f"/start /help /clear\n\n"
        f"Envíame cualquier mensaje y te responderé con IA. 🤖"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /help."""
    await update.message.reply_text(
        "🤖 *Ayuda del Bot ProfeOnline*\n\n"
        "*📋 Sistema de Planificación:*\n"
        "`/plan <idea>` - Planificar funcionalidad con IA\n"
        "`/issue <título>` - Crear issue en GitHub\n"
        "`/status` - Ver planes pendientes/aprobados\n"
        "`/approve` - Aprobar plan actual\n\n"
        "*🔗 Integración GitHub (Fase 2):*\n"
        "`/issues` - Listar issues abiertos\n"
        "`/activity` - Ver actividad reciente\n"
        "`/comment <#> <texto>` - Comentar en issue\n\n"
        "*🔧 Comandos Generales:*\n"
        "`/start` - Reiniciar conversación\n"
        "`/help` - Mostrar esta ayuda\n"
        "`/clear` - Limpiar historial\n\n"
        "*🔄 Flujo de Trabajo:*\n"
        "1. `/plan` → describe tu idea\n"
        "2. Refina con conversación\n"
        "3. `/approve` → aprueba el plan\n"
        "4. `/issue` → crea issue automático\n"
        "5. @copilot implementa cambios\n"
        "6. `/activity` → ver progreso",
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
    """Maneja el comando /issue - Crea un issue en GitHub automáticamente."""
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
            "Se creará un issue en GitHub y se asignará a @copilot.",
            parse_mode='Markdown'
        )
        return
    
    await update.message.chat.send_action("typing")
    
    plans = get_user_plans(user_id)
    current_plan = plans.get("current_plan")
    
    # Construir descripción del issue
    if current_plan:
        description = f"""## 📋 Descripción
{current_plan['idea']}

## 📝 Plan de Implementación
{current_plan['plan']}

## 🤖 Instrucciones para @copilot
Por favor implementa este plan siguiendo los pasos descritos.
Confirma cuando hayas completado los cambios.

---
*Issue creado automáticamente por ProfeOnline Bot*
*Creado: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
"""
    else:
        description = f"""## 📋 Descripción
{title}

## 📝 Tareas
- [ ] Analizar requisitos
- [ ] Implementar funcionalidad
- [ ] Agregar tests
- [ ] Documentar cambios

## 🤖 Instrucciones para @copilot
Por favor implementa esta funcionalidad.
Confirma cuando hayas completado los cambios.

---
*Issue creado automáticamente por ProfeOnline Bot*
*Creado: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
"""
    
    # Intentar crear issue usando GitHub API
    if github_token:
        result = await github_create_issue(title, description, ["enhancement", "copilot"])
        
        if result.get("success"):
            # Guardar referencia del issue
            created_issues[result["number"]] = {
                "user_id": user_id,
                "title": title,
                "status": "open",
                "created_at": datetime.now().isoformat()
            }
            
            await update.message.reply_text(
                f"✅ *Issue Creado Exitosamente*\n\n"
                f"🎫 *Issue #{result['number']}*\n"
                f"*Título:* {title}\n\n"
                f"🔗 [Ver en GitHub]({result['url']})\n\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"El issue ha sido creado y está listo para @copilot.\n"
                f"Recibirás notificaciones cuando haya actividad.",
                parse_mode='Markdown',
                disable_web_page_preview=True
            )
            
            # Limpiar plan actual si existía
            if current_plan:
                plans["approved_plans"].append(current_plan)
                plans["current_plan"] = None
        else:
            # Fallback: mostrar contenido para crear manualmente
            await update.message.reply_text(
                f"⚠️ *No se pudo crear el issue automáticamente*\n"
                f"Error: {result.get('error', 'Desconocido')}\n\n"
                f"📝 *Crea el issue manualmente:*\n"
                f"🔗 [Crear Issue](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/new)\n\n"
                f"*Título:* `{title}`\n\n"
                f"*Contenido:*\n```\n{description[:600]}...\n```",
                parse_mode='Markdown',
                disable_web_page_preview=True
            )
    else:
        # Sin token de GitHub: mostrar instrucciones manuales
        await update.message.reply_text(
            f"🎫 *Issue Preparado*\n\n"
            f"*Título:* {title}\n\n"
            f"⚠️ GitHub token no configurado para crear issues automáticamente.\n\n"
            f"📝 *Crea el issue manualmente:*\n"
            f"🔗 [Crear Issue](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/new)\n\n"
            f"💡 *Tip:* Configura `GITHUB_TOKEN` para crear issues automáticamente.",
            parse_mode='Markdown',
            disable_web_page_preview=True
        )
    
    # Guardar como plan pendiente
    plans["pending_plans"].append({
        "type": "issue",
        "title": title,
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


# ==================== Phase 2: GitHub Integration Commands ====================

async def activity_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /activity - Muestra actividad reciente del repositorio."""
    await update.message.chat.send_action("typing")
    
    if not github_token:
        await update.message.reply_text(
            "⚠️ *GitHub token no configurado*\n\n"
            "Para ver la actividad del repo, configura `GITHUB_TOKEN`.",
            parse_mode='Markdown'
        )
        return
    
    activities = await github_get_recent_activity()
    
    if not activities:
        await update.message.reply_text(
            "📭 No se encontró actividad reciente o hubo un error.",
            parse_mode='Markdown'
        )
        return
    
    text = f"📊 *Actividad Reciente*\n"
    text += f"*Repo:* {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}\n\n"
    
    commits = [a for a in activities if a["type"] == "commit"]
    prs = [a for a in activities if a["type"] == "pr"]
    
    if commits:
        text += "*🔨 Commits Recientes:*\n"
        for c in commits[:5]:
            text += f"  • `{c['sha']}` {c['message']}\n"
        text += "\n"
    
    if prs:
        text += "*🔀 Pull Requests:*\n"
        for pr in prs[:5]:
            status_emoji = "🟢" if pr["state"] == "open" else "🟣" if pr["state"] == "merged" else "🔴"
            text += f"  • {status_emoji} #{pr['number']} {pr['title']}\n"
    
    text += f"\n🔗 [Ver en GitHub](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME})"
    
    await update.message.reply_text(text, parse_mode='Markdown', disable_web_page_preview=True)


async def issues_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /issues - Lista issues abiertos del repositorio."""
    await update.message.chat.send_action("typing")
    
    if not github_token:
        await update.message.reply_text(
            "⚠️ *GitHub token no configurado*\n\n"
            "Para ver los issues, configura `GITHUB_TOKEN`.",
            parse_mode='Markdown'
        )
        return
    
    issues = await github_get_issues(state="open")
    
    if not issues:
        await update.message.reply_text(
            "📭 No hay issues abiertos actualmente.\n\n"
            "Usa `/issue <título>` para crear uno nuevo.",
            parse_mode='Markdown'
        )
        return
    
    text = f"🎫 *Issues Abiertos*\n"
    text += f"*Repo:* {GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}\n\n"
    
    for issue in issues[:10]:
        # Verificar si es un PR (los PRs también aparecen como issues)
        if "pull_request" in issue:
            continue
            
        labels = [l["name"] for l in issue.get("labels", [])]
        labels_str = f" `{', '.join(labels)}`" if labels else ""
        
        text += f"• *#{issue['number']}* {issue['title'][:40]}{'...' if len(issue['title']) > 40 else ''}{labels_str}\n"
    
    text += f"\n🔗 [Ver todos](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues)"
    
    await update.message.reply_text(text, parse_mode='Markdown', disable_web_page_preview=True)


async def comment_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja el comando /comment - Agrega comentario a un issue."""
    user = update.effective_user
    if not user:
        return
    
    args = context.args
    if not args or len(args) < 2:
        await update.message.reply_text(
            "💬 *Comando /comment*\n\n"
            "Uso: `/comment <número_issue> <mensaje>`\n\n"
            "*Ejemplo:*\n"
            "`/comment 123 Por favor también agregar validación de entrada`",
            parse_mode='Markdown'
        )
        return
    
    try:
        issue_number = int(args[0])
        comment_text = ' '.join(args[1:])
    except ValueError:
        await update.message.reply_text("❌ El número de issue debe ser un número válido.")
        return
    
    if not github_token:
        await update.message.reply_text(
            "⚠️ *GitHub token no configurado*\n\n"
            "Para comentar en issues, configura `GITHUB_TOKEN`.",
            parse_mode='Markdown'
        )
        return
    
    await update.message.chat.send_action("typing")
    
    # Agregar información del usuario al comentario
    full_comment = f"{comment_text}\n\n---\n*Comentario enviado desde Telegram por @{user.username or user.first_name}*"
    
    success = await github_add_comment(issue_number, full_comment)
    
    if success:
        await update.message.reply_text(
            f"✅ *Comentario agregado*\n\n"
            f"Tu comentario fue agregado al issue #{issue_number}.\n\n"
            f"🔗 [Ver issue](https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues/{issue_number})",
            parse_mode='Markdown',
            disable_web_page_preview=True
        )
    else:
        await update.message.reply_text(
            f"❌ No se pudo agregar el comentario al issue #{issue_number}.\n"
            "Verifica que el número de issue sea correcto.",
            parse_mode='Markdown'
        )


# ==================== End Phase 2 Commands ====================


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
    global ai_client, github_token
    
    # Obtener el token del bot desde las variables de entorno
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    sambanova_api_key = os.getenv('SAMBANOVA_API_KEY')
    github_token = os.getenv('GITHUB_TOKEN')
    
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
    
    # Verificar GitHub token
    if github_token:
        logger.info("✅ GitHub token configurado. Integración con GitHub API activa.")
    else:
        logger.warning("⚠️ GitHub token no configurado. Algunas funciones estarán limitadas.")

    # Crear la aplicación del bot
    application = Application.builder().token(token).build()

    # Agregar manejadores de comandos básicos
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("clear", clear_history))
    
    # Comandos de planificación (Fase 1)
    application.add_handler(CommandHandler("plan", plan_command))
    application.add_handler(CommandHandler("issue", issue_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("approve", approve_command))
    
    # Comandos de integración GitHub (Fase 2)
    application.add_handler(CommandHandler("issues", issues_command))
    application.add_handler(CommandHandler("activity", activity_command))
    application.add_handler(CommandHandler("comment", comment_command))

    # Agregar manejador para mensajes de texto
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Iniciar el bot
    logger.info("🚀 Bot iniciado. Presiona Ctrl+C para detener.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
