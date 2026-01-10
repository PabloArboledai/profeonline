# Dashboard - Panel de Control Telegram-Copilot

Panel web para gestionar el sistema de bots de Telegram con integración a GitHub Copilot.

## Características

- 📊 **Dashboard principal** con estadísticas en tiempo real
- 💬 **Historial de conversaciones** de Telegram y Copilot
- 🚀 **Gestión de deploy** con instrucciones para múltiples plataformas
- ⚙️ **Configuración centralizada** de API keys y tokens
- 🔄 **WebSocket en tiempo real** para actualizaciones instantáneas

## Requisitos

- Python 3.9+
- pip

## Instalación Local

```bash
# Clonar el repo
git clone https://github.com/PabloArboledai/profeonline
cd profeonline/dashboard

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o: venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Ejecutar
python app.py
```

El dashboard estará disponible en http://localhost:5000

## Estructura

```
dashboard/
├── app.py                 # Aplicación Flask principal
├── requirements.txt       # Dependencias
├── .env.example          # Plantilla de configuración
├── templates/            # Plantillas HTML
│   ├── index.html        # Dashboard principal
│   ├── settings.html     # Configuración
│   ├── conversations.html # Historial de conversaciones
│   └── deploy.html       # Gestión de deploy
└── static/
    ├── css/
    │   └── style.css     # Estilos
    └── js/
        └── main.js       # JavaScript principal
```

## API Endpoints

### Configuración
- `GET /api/config` - Obtener configuración (valores sensibles enmascarados)
- `POST /api/config` - Actualizar configuración
- `DELETE /api/config/<key>` - Eliminar una configuración

### Conversaciones
- `GET /api/conversations` - Obtener historial de conversaciones
- `POST /api/conversations` - Agregar mensaje

### Copilot
- `POST /api/copilot/send` - Enviar solicitud a Copilot (crea Issue en GitHub)
- `GET /api/copilot/requests` - Obtener solicitudes a Copilot
- `POST /api/copilot/response` - Recibir respuesta de Copilot (webhook)

### Telegram
- `POST /api/telegram/send` - Enviar mensaje a Telegram
- `POST /api/telegram/webhook` - Recibir mensajes de Telegram

### Hosting
- `GET /api/hosting` - Obtener plataformas de hosting
- `POST /api/hosting/<platform>` - Actualizar configuración de plataforma

### Estadísticas
- `GET /api/stats` - Obtener estadísticas del dashboard

## WebSocket Events

### Eventos emitidos por el servidor
- `connected` - Conexión establecida
- `new_message` - Nuevo mensaje recibido
- `copilot_request_created` - Issue creado para Copilot
- `copilot_response` - Respuesta de Copilot recibida
- `telegram_message` - Mensaje de Telegram recibido

### Eventos del cliente
- `send_message` - Enviar mensaje desde el dashboard

## Deploy

El dashboard puede ejecutarse junto con el bot de Telegram. Usa los mismos archivos de configuración:

- `fly.toml` - Fly.io
- `railway.json` - Railway
- `render.yaml` - Render
- `docker-compose.yml` - Docker

Para ejecutar ambos servicios, modifica el `Procfile` o `docker-compose.yml` para incluir el dashboard.

## Seguridad

- Todas las credenciales se almacenan de forma segura en SQLite
- Los valores sensibles se enmascaran en la API
- WebSocket usa autenticación por sesión
- Se recomienda usar HTTPS en producción
