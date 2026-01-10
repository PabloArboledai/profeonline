# ProfeOnline - Bot de Telegram con IA (SambaNova)

Bot de Telegram para ProfeOnline que permite recibir comandos y responder mensajes usando inteligencia artificial con SambaNova (Meta-Llama-3.3-70B-Instruct).

## 🚀 Comenzar

### Prerrequisitos

- Python 3.8 o superior
- Una cuenta de Telegram
- Un token de bot de Telegram (obtenido de @BotFather)
- Una API key de SambaNova (obtenida de https://cloud.sambanova.ai/apis)

### Instalación

1. **Clona el repositorio**
   ```bash
   git clone https://github.com/PabloArboledai/profeonline.git
   cd profeonline
   ```

2. **Instala las dependencias**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configura las credenciales**
   
   a. Crea un archivo `.env` en la raíz del proyecto:
   ```bash
   cp .env.example .env
   ```
   
   b. Edita el archivo `.env` con tus credenciales:
   ```
   TELEGRAM_BOT_TOKEN=tu_token_de_telegram
   SAMBANOVA_API_KEY=tu_api_key_de_sambanova
   ```

   **Para obtener el token de Telegram:**
   - Abre Telegram y busca `@BotFather`
   - Envía `/newbot` y sigue las instrucciones
   - Copia el token que te proporcione

   **Para obtener la API key de SambaNova:**
   - Ve a https://cloud.sambanova.ai/apis
   - Crea una nueva API key y cópiala

### Ejecutar el Bot Localmente

```bash
python src/bot.py
```

## 🚀 Despliegue en Modal.com

Modal.com permite ejecutar el bot de forma continua en la nube.

### Configuración de Modal

1. **Instala Modal CLI**
   ```bash
   pip install modal
   ```

2. **Configura tu token de Modal**
   ```bash
   modal token set --token-id tu_token_id --token-secret tu_token_secret
   ```

3. **Crea los secretos en Modal**
   ```bash
   modal secret create telegram-bot-secrets \
     TELEGRAM_BOT_TOKEN=tu_token_de_telegram \
     SAMBANOVA_API_KEY=tu_api_key_de_sambanova
   ```

4. **Despliega el bot**
   ```bash
   modal deploy modal_app.py
   ```

### Ejecutar en Modal (modo desarrollo)

```bash
modal run modal_app.py
```

## 📱 Uso del Bot

Una vez que el bot esté ejecutándose:

1. **Abre Telegram** y busca tu bot por el nombre que le diste a @BotFather
2. **Inicia la conversación** enviando `/start`
3. **Envía cualquier mensaje** y el bot te responderá usando IA

### Comandos Disponibles

| Comando | Descripción |
|---------|-------------|
| `/start` | Inicia/reinicia la conversación con el bot |
| `/help` | Muestra la ayuda con todos los comandos |
| `/clear` | Limpia el historial de conversación |

### Características

- 🤖 **Respuestas con IA**: Usa Meta-Llama-3.3-70B-Instruct de SambaNova
- 💬 **Memoria de conversación**: El bot recuerda el contexto de la conversación
- 🇪🇸 **Respuestas en español**: Configurado para responder en español
- ⌨️ **Indicador de escritura**: Muestra cuando el bot está "escribiendo"
- ☁️ **Despliegue en Modal**: Ejecución continua en la nube

## 📁 Estructura del Proyecto

```
profeonline/
├── README.md
├── requirements.txt
├── modal_app.py        # Despliegue en Modal.com
├── .env.example
├── .env (crear localmente)
└── src/
    ├── __init__.py
    └── bot.py
```

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor, abre un issue o pull request.

## 📄 Licencia

Este proyecto está bajo la Licencia MIT