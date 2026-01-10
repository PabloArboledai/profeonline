# 🤖 ProfeOnline Telegram Bot - AI Chat System

Sistema de comunicación en tiempo real entre Telegram y una IA conversacional que puede interactuar con el repositorio de GitHub, **incluyendo integración con GitHub Copilot**.

## 🏗️ Arquitectura

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   Telegram      │      │   Bot Server     │      │   AI Provider   │
│   User/Chat     │◄────►│   (Python)       │◄────►│   (OpenAI/      │
│                 │      │                  │      │   Claude/Local) │
└─────────────────┘      └────────┬─────────┘      └─────────────────┘
                                  │
                                  ▼
                         ┌──────────────────┐
                         │   GitHub API     │
                         │   (Issues, PRs)  │
                         └────────┬─────────┘
                                  │
                                  ▼
                         ┌──────────────────┐      ┌─────────────────┐
                         │  GitHub Actions  │◄────►│ GitHub Copilot  │
                         │  (Notifier)      │      │ (Coding Agent)  │
                         └──────────────────┘      └─────────────────┘
```

## 🤖 Integración con GitHub Copilot

### Flujo de Comunicación

1. **Usuario envía mensaje** via `/copilot <instrucción>` en Telegram
2. **Bot crea un Issue** en GitHub con etiquetas especiales
3. **Copilot procesa** el issue y responde
4. **GitHub Action detecta** la respuesta de Copilot
5. **Bot notifica** al usuario en Telegram con la respuesta

### Comandos Copilot

| Comando | Descripción |
|---------|-------------|
| `/copilot <mensaje>` | Envía una solicitud a GitHub Copilot |
| `/pending` | Ver tus solicitudes pendientes |

### Ejemplo de Uso

```
Usuario: /copilot Crea una función para validar emails en Python

Bot: ✅ Solicitud enviada a Copilot
     📋 Issue #42 creado
     ⏳ Copilot procesará tu solicitud...

[Copilot responde en el issue]

Bot: 🤖 ¡Copilot ha respondido!
     📋 Issue #42
     Respuesta: [código de la función]
```

## 🔒 Seguridad

### Principios de Seguridad Implementados

1. **Sin tokens hardcodeados**: Todos los tokens se manejan via variables de entorno o GitHub Secrets
2. **Cifrado en tránsito**: HTTPS/TLS obligatorio para todas las comunicaciones
3. **Autenticación de usuarios**: Lista blanca de IDs de Telegram autorizados
4. **Rate limiting**: Protección contra spam y abuso
5. **Validación de webhooks**: Verificación de origen de requests
6. **Principio de mínimo privilegio**: Solo los permisos necesarios en tokens

### Manejo de Credenciales

```bash
# NUNCA hagas esto:
TELEGRAM_TOKEN = "hardcoded_token"  # ❌ INSEGURO

# SIEMPRE usa esto:
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")  # ✅ SEGURO
```

## 📁 Estructura del Proyecto

```
telegram-bot/
├── src/
│   ├── __init__.py
│   ├── bot.py              # Bot principal de Telegram
│   ├── ai_handler.py       # Integración con IA (OpenAI/Claude)
│   ├── github_handler.py   # Integración con GitHub API
│   ├── copilot_bridge.py   # Puente Telegram ↔ GitHub Copilot
│   ├── notify.py           # Script de notificaciones
│   ├── security.py         # Validación y seguridad
│   └── config.py           # Configuración desde env vars
├── config/
│   ├── .env.example        # Template de variables de entorno
│   └── allowed_users.json  # Lista de usuarios autorizados
├── requirements.txt
├── Dockerfile
└── README.md

.github/workflows/
├── telegram-bot-deploy.yml   # CI/CD del bot
└── copilot-notifier.yml      # Notificador de respuestas Copilot
```

## 🚀 Instalación y Configuración

### 1. Prerrequisitos

- Python 3.10+
- Cuenta de Telegram y bot creado via @BotFather
- API Key de OpenAI o Anthropic (opcional para IA)
- Personal Access Token de GitHub (para operaciones del repo)

### 2. Configuración de Secrets

#### En Desarrollo Local

```bash
# Copia el template de variables de entorno
cp config/.env.example config/.env

# Edita con tus credenciales (NUNCA commit este archivo)
nano config/.env
```

#### En GitHub Actions (Producción)

1. Ve a **Settings > Secrets and variables > Actions**
2. Añade los siguientes secrets:
   - `TELEGRAM_BOT_TOKEN`: Token del bot de @BotFather
   - `OPENAI_API_KEY` o `ANTHROPIC_API_KEY`: Para la IA
   - `GITHUB_PAT`: Personal Access Token para operaciones del repo
   - `ALLOWED_USER_IDS`: IDs de Telegram autorizados (comma-separated)

### 3. Instalación

```bash
cd telegram-bot

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o: .\venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar el bot
python src/bot.py
```

### 4. Despliegue con Docker

```bash
# Construir imagen
docker build -t profeonline-telegram-bot .

# Ejecutar con variables de entorno
docker run -d \
  -e TELEGRAM_BOT_TOKEN="$TELEGRAM_BOT_TOKEN" \
  -e OPENAI_API_KEY="$OPENAI_API_KEY" \
  -e GITHUB_PAT="$GITHUB_PAT" \
  -e ALLOWED_USER_IDS="123456789,987654321" \
  profeonline-telegram-bot
```

## 💬 Comandos del Bot

| Comando | Descripción |
|---------|-------------|
| `/start` | Inicia el bot y muestra bienvenida |
| `/help` | Muestra ayuda y comandos disponibles |
| `/chat <mensaje>` | Envía un mensaje a la IA |
| `/status` | Muestra el estado del repositorio |
| `/issues` | Lista issues abiertos del repo |
| `/pr` | Lista pull requests abiertas |
| `/create_issue <título>` | Crea un nuevo issue |

## 🔌 Modos de Comunicación

### Long Polling (Desarrollo)
- No requiere URL pública
- Fácil de depurar
- Ideal para desarrollo local

### Webhooks (Producción)
- Más eficiente en recursos
- Requiere HTTPS y URL pública
- Respuesta más rápida

## 🛡️ Consideraciones de Seguridad Adicionales

### Token del Bot Expuesto

⚠️ **IMPORTANTE**: Si el token del bot fue compartido públicamente (como en el issue original), debes:

1. **Revocar el token actual** inmediatamente via @BotFather
2. Usar `/revoke` para obtener un nuevo token
3. Actualizar el token en GitHub Secrets

### Validación de Usuarios

El bot puede funcionar de dos maneras:

**Modo abierto** (sin whitelist):
```python
ALLOWED_USER_IDS=  # Vacío = responde a TODOS los usuarios
```

**Modo restringido** (con whitelist):
```python
ALLOWED_USER_IDS=123456789,987654321  # Solo estos usuarios pueden usar el bot
```

Para obtener tu ID de Telegram, usa @userinfobot o @getmyid_bot.

## 🔧 Arquitectura de IA

### Proveedores Soportados

1. **OpenAI (GPT-4/GPT-4-turbo)**
   - Ideal para tareas generales
   - Excelente documentación
   - Más económico para alto volumen

2. **Anthropic (Claude)**
   - Mejor para análisis de código
   - Mayor contexto (200k tokens)
   - Más seguro para tareas complejas

3. **Local (Ollama/LLaMA)**
   - Sin costos de API
   - Total privacidad de datos
   - Requiere hardware adecuado

## 📝 Ejemplo de Uso

```
Usuario: /chat ¿Cuáles son los últimos commits del repo?

Bot: 🤖 Consultando el repositorio...

Los últimos 5 commits son:
1. feat: Add user authentication - hace 2 horas
2. fix: Resolve login bug - hace 1 día
3. docs: Update README - hace 2 días
...
```

## 🤝 Contribuir

1. Fork el repositorio
2. Crea una rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Add nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

## 📄 Licencia

MIT License - ver [LICENSE](../LICENSE) para más detalles.
