# ProfeOnline 🤖

Plataforma de automatización de chats que conecta agentes de GitHub con Telegram para gestionar repositorios, issues, pull requests y más desde tu chat de Telegram.

## 🌟 Características

- **Integración GitHub-Telegram**: Conecta tu cuenta de GitHub con Telegram para recibir notificaciones y ejecutar comandos.
- **Agentes Inteligentes**: Configura agentes automatizados que responden a eventos de GitHub.
- **Gestión de Repositorios**: Crea issues, revisa PRs, merge y más desde Telegram.
- **Notificaciones en Tiempo Real**: Recibe alertas instantáneas de actividad en tus repositorios.
- **Comandos Personalizables**: Define comandos personalizados para automatizar tareas repetitivas.
- **Panel de Control**: Dashboard para gestionar tus agentes y configuraciones.

## 🚀 Tecnologías

- **Frontend**: React 18 + TypeScript + Vite
- **Estilos**: Tailwind CSS
- **Estado**: React Context + Hooks
- **Routing**: React Router v6
- **Testing**: Vitest + React Testing Library
- **Linting**: ESLint + Prettier

## 📋 Requisitos Previos

- Node.js 18 o superior
- npm 9 o superior
- Token de Bot de Telegram
- Token de acceso de GitHub

## 🛠️ Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/PabloArboledai/profeonline.git
cd profeonline
```

2. Instala las dependencias:
```bash
npm install
```

3. Inicia el servidor de desarrollo:
```bash
npm run dev
```

4. Abre tu navegador en `http://localhost:5173`

## 📦 Scripts Disponibles

| Comando | Descripción |
|---------|-------------|
| `npm run dev` | Inicia el servidor de desarrollo |
| `npm run build` | Construye la aplicación para producción |
| `npm run preview` | Previsualiza la build de producción |
| `npm run test` | Ejecuta los tests |
| `npm run test:coverage` | Ejecuta los tests con cobertura |
| `npm run lint` | Ejecuta el linter |
| `npm run format` | Formatea el código con Prettier |

## 🏗️ Estructura del Proyecto

```
profeonline/
├── src/
│   ├── components/       # Componentes reutilizables de UI
│   ├── pages/           # Páginas/vistas de la aplicación
│   ├── hooks/           # Custom hooks de React
│   ├── context/         # Contextos de React para estado global
│   ├── services/        # Servicios y llamadas a API
│   ├── types/           # Definiciones de tipos TypeScript
│   ├── utils/           # Funciones utilitarias
│   ├── styles/          # Estilos globales
│   ├── App.tsx          # Componente principal
│   └── main.tsx         # Punto de entrada
├── public/              # Archivos estáticos
├── tests/               # Tests
└── docs/                # Documentación adicional
```

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Por favor, lee nuestra [Guía de Contribución](CONTRIBUTING.md) antes de enviar un Pull Request.

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

## 📞 Contacto

- **Proyecto**: [ProfeOnline](https://github.com/PabloArboledai/profeonline)
- **Issues**: [Reportar un problema](https://github.com/PabloArboledai/profeonline/issues)