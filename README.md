# ProfeOnline

Plataforma educativa con integración de IA y automatización via Telegram.

## 🤖 Telegram Bot

Este repositorio incluye un bot de Telegram que permite:

- 💬 **Chat con IA**: Conversa con GPT-4/Claude directamente desde Telegram
- 📊 **Gestión de GitHub**: Consulta issues, PRs, commits del repositorio
- 🔗 **Puente Copilot**: Envía solicitudes a GitHub Copilot y recibe respuestas en Telegram
- 🔒 **Seguridad**: Autenticación por whitelist, rate limiting, validación de inputs

### Inicio Rápido

```bash
cd telegram-bot
pip install -r requirements.txt
# Configurar variables de entorno (ver config/.env.example)
python src/bot.py
```

## 🖥️ Dashboard Web

Panel de control web para gestionar todo el sistema:

- 📊 **Estadísticas** en tiempo real
- 💬 **Historial de conversaciones** de Telegram y Copilot
- 🚀 **Gestión de deploy** con instrucciones para múltiples plataformas
- ⚙️ **Configuración centralizada** de API keys

```bash
cd dashboard
pip install -r requirements.txt
python app.py
# Abre http://localhost:5000
```

## 🚀 Deploy

Archivos de configuración listos para múltiples plataformas:

| Plataforma | Archivo | Free Tier | Sin Tarjeta |
|------------|---------|-----------|-------------|
| Fly.io | `fly.toml` | ✅ | ✅ |
| Koyeb | `koyeb.yaml` | ✅ | ✅ |
| Railway | `railway.json` | ✅ $5/mes | ✅ |
| Render | `render.yaml` | ✅ | ❌ |
| Docker | `docker-compose.yml` | ✅ | ✅ |

### Documentación

- [README del Bot](telegram-bot/README.md) - Guía de instalación y uso
- [README del Dashboard](dashboard/README.md) - Panel de control web
- [Arquitectura Técnica](docs/TECHNICAL_ARCHITECTURE.md) - Documentación técnica completa

## 📁 Estructura del Proyecto

```
profeonline/
├── telegram-bot/           # Bot de Telegram con IA
│   ├── src/               # Código fuente
│   ├── config/            # Configuración
│   └── Dockerfile         # Contenedor Docker
├── dashboard/             # Panel de control web
│   ├── app.py            # Aplicación Flask
│   ├── templates/        # Plantillas HTML
│   └── static/           # CSS y JavaScript
├── docs/                  # Documentación técnica
└── .github/workflows/     # CI/CD con GitHub Actions
```

## 🔒 Seguridad

**IMPORTANTE**: Nunca compartas tokens o credenciales en el código o issues públicos.

Todas las credenciales deben configurarse como:
- Variables de entorno locales
- GitHub Secrets para CI/CD
- Secrets managers para producción

## 📄 Licencia

MIT License