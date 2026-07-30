# ProfeOnline

[![CI](https://github.com/PabloArboledai/profeonline/workflows/CI/badge.svg)](https://github.com/PabloArboledai/profeonline/actions)

## 🎓 Online Tutoring & GitHub Automation Platform

ProfeOnline is a comprehensive platform that combines:
- **Online Tutoring Platform**: Connect teachers with students through a modern React web application
- **Telegram Bot Integration**: AI-powered bot for managing GitHub workflows and communication
- **Dashboard**: Web-based control panel for monitoring and managing bot operations

## 📁 Project Structure

```
profeonline/
├── frontend/              # React 18 + TypeScript + Vite tutoring platform
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── pages/         # Page components
│   │   ├── context/       # React context providers
│   │   ├── hooks/         # Custom React hooks
│   │   ├── services/      # API and data services
│   │   ├── types/         # TypeScript type definitions
│   │   └── test/          # Unit tests
│   └── package.json
├── telegram-bot/          # Telegram Bot with GitHub Integration
│   ├── src/
│   │   ├── bot.py         # Main bot logic
│   │   ├── ai_handler.py  # AI response handling
│   │   ├── github_handler.py
│   │   └── copilot_bridge.py
│   ├── config/
│   └── requirements.txt
├── modal-bot/             # SambaNova AI Bot (Modal.com deployment)
│   ├── modal_app.py       # Modal serverless function
│   └── src/bot.py
├── dashboard/             # Flask-based web dashboard
│   ├── app.py
│   ├── templates/
│   └── static/
├── docs/                  # Documentation
│   ├── DEPLOYMENT_GUIDE.md
│   └── TECHNICAL_ARCHITECTURE.md
├── .github/workflows/     # CI/CD pipelines
├── docker-compose.yml     # Container orchestration
└── Various deployment configs (fly.toml, railway.json, etc.)
```

## 🚀 Quick Start

### Frontend (React Tutoring Platform)

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

### Telegram Bot (with GitHub Integration)

```bash
cd telegram-bot
pip install -r requirements.txt
cp config/.env.example config/.env
# Edit .env with your credentials
python -m src.bot
```

### SambaNova Modal Bot

```bash
cd modal-bot
pip install modal
modal deploy modal_app.py
```

### Dashboard

```bash
cd dashboard
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

### Docker (All Services)

```bash
docker-compose up -d
```

## 🔧 Configuration

### Required Environment Variables

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API token |
| `GITHUB_PAT` | GitHub Personal Access Token |
| `GITHUB_REPO` | Repository (owner/repo format) |
| `OPENAI_API_KEY` | OpenAI API key (optional) |
| `ANTHROPIC_API_KEY` | Anthropic API key (optional) |
| `SAMBANOVA_API_KEY` | SambaNova API key (for modal-bot) |

## 📖 Documentation

- [Deployment Guide](./docs/DEPLOYMENT_GUIDE.md) - Deploy to Railway, Render, Fly.io, Koyeb, Heroku
- [Technical Architecture](./docs/TECHNICAL_ARCHITECTURE.md) - System design and components
- [Contributing Guide](./CONTRIBUTING.md) - How to contribute to this project
- [Agent Coordination](./AGENT_COORDINATION.md) - Multi-agent development coordination

## ✨ Features

### Frontend
- 📚 Teacher search with filters (subject, price, rating)
- 👤 Detailed teacher profiles
- 📧 Contact form with FAQ
- 📱 Responsive design
- 🧪 18+ unit tests

### Telegram Bot
- 🤖 AI-powered responses (OpenAI, Anthropic, SambaNova)
- 📋 GitHub issue creation and management
- 🔔 PR/Issue notification to Telegram
- 📝 Planning commands (/plan, /issue, /status, /approve)
- 🔄 Copilot bridge for indirect communication

### Dashboard
- 📊 Metrics and analytics
- 💬 Conversation history
- 🚀 Deployment management
- ⚙️ Settings configuration

## 🤝 Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines on how to contribute.

## 📄 License

MIT License - See [LICENSE](./LICENSE) file for details.

---

Built with ❤️ by ProfeOnline Team