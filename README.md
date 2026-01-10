# ProfeOnline - Bot de Telegram con IA

Bot de Telegram para ProfeOnline que permite recibir comandos y responder mensajes usando inteligencia artificial (OpenAI GPT).

## 🚀 Comenzar

### Prerrequisitos

- Python 3.8 o superior
- Una cuenta de Telegram
- Un token de bot de Telegram (obtenido de @BotFather)
- Una API key de OpenAI (obtenida de https://platform.openai.com/api-keys)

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
   OPENAI_API_KEY=tu_api_key_de_openai
   ```

   **Para obtener el token de Telegram:**
   - Abre Telegram y busca `@BotFather`
   - Envía `/newbot` y sigue las instrucciones
   - Copia el token que te proporcione

   **Para obtener la API key de OpenAI:**
   - Ve a https://platform.openai.com/api-keys
   - Crea una nueva API key y cópiala

### Ejecutar el Bot

```bash
python src/bot.py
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

- 🤖 **Respuestas con IA**: Usa GPT-3.5-turbo para generar respuestas inteligentes
- 💬 **Memoria de conversación**: El bot recuerda el contexto de la conversación
- 🇪🇸 **Respuestas en español**: Configurado para responder en español
- ⌨️ **Indicador de escritura**: Muestra cuando el bot está "escribiendo"

## 🔧 Configuración con GitHub Actions

Para ejecutar el bot de forma continua, puedes configurarlo como un secreto en GitHub:

1. Ve a tu repositorio en GitHub
2. Settings > Secrets and variables > Actions
3. Agrega los siguientes secretos:
   - `TELEGRAM_BOT_TOKEN`: Tu token del bot
   - `OPENAI_API_KEY`: Tu API key de OpenAI

## 📁 Estructura del Proyecto

```
profeonline/
├── README.md
├── requirements.txt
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