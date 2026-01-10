# ProfeOnline

Plataforma educativa con integración de IA y automatización via Telegram.

## 🤖 Telegram Bot

Este repositorio incluye un bot de Telegram que permite:

- 💬 **Chat con IA**: Conversa con GPT-4/Claude directamente desde Telegram
- 📊 **Gestión de GitHub**: Consulta issues, PRs, commits del repositorio
- 🔒 **Seguridad**: Autenticación por whitelist, rate limiting, validación de inputs

### Inicio Rápido

```bash
cd telegram-bot
pip install -r requirements.txt
# Configurar variables de entorno (ver config/.env.example)
python src/bot.py
```

### Documentación

- [README del Bot](telegram-bot/README.md) - Guía de instalación y uso
- [Arquitectura Técnica](docs/TECHNICAL_ARCHITECTURE.md) - Documentación técnica completa

## 📁 Estructura del Proyecto

```
profeonline/
├── telegram-bot/           # Bot de Telegram con IA
│   ├── src/               # Código fuente
│   ├── config/            # Configuración
│   └── Dockerfile         # Contenedor Docker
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