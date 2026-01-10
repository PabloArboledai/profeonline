# ProfeOnline - Bot de Telegram

Bot de Telegram para ProfeOnline que permite recibir comandos y responder mensajes.

## 🚀 Comenzar

### Prerrequisitos

- Python 3.8 o superior
- Una cuenta de Telegram
- Un token de bot de Telegram (obtenido de @BotFather)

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

3. **Configura el token del bot**
   
   a. Abre Telegram y busca `@BotFather`
   
   b. Envía `/newbot` y sigue las instrucciones para crear tu bot
   
   c. BotFather te dará un token. Cópialo.
   
   d. Crea un archivo `.env` en la raíz del proyecto:
   ```bash
   cp .env.example .env
   ```
   
   e. Edita el archivo `.env` y reemplaza `your_bot_token_here` con tu token:
   ```
   TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
   ```

### Ejecutar el Bot

```bash
python src/bot.py
```

## 📱 Uso del Bot

Una vez que el bot esté ejecutándose:

1. **Abre Telegram** y busca tu bot por el nombre que le diste a @BotFather
2. **Inicia la conversación** enviando `/start`
3. **Envía comandos** o mensajes de texto

### Comandos Disponibles

| Comando | Descripción |
|---------|-------------|
| `/start` | Inicia la conversación con el bot |
| `/help` | Muestra la ayuda con todos los comandos |
| `/echo <mensaje>` | El bot repite tu mensaje |

### Mensajes de Texto

También puedes enviar cualquier mensaje de texto y el bot te responderá confirmando que lo recibió.

## 🔧 Personalización

Puedes agregar más funcionalidades editando el archivo `src/bot.py`:

- Agregar nuevos comandos creando nuevas funciones `async` y registrándolas con `CommandHandler`
- Modificar la lógica de `handle_message` para procesar mensajes de forma más inteligente
- Integrar con APIs externas o bases de datos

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