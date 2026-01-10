# ProfeOnline 📚

Plataforma de tutorías online que conecta profesores con estudiantes para clases particulares virtuales.

## 🌟 Características

- **Perfiles de Profesores**: Los profesores pueden crear perfiles detallados con su experiencia, especialidades y disponibilidad.
- **Búsqueda de Tutores**: Los estudiantes pueden buscar tutores por materia, precio, disponibilidad y calificaciones.
- **Reserva de Clases**: Sistema intuitivo para programar clases virtuales.
- **Videollamadas Integradas**: Realiza clases en vivo directamente en la plataforma.
- **Sistema de Calificaciones**: Los estudiantes pueden calificar y dejar reseñas de sus profesores.
- **Panel de Control**: Dashboard personalizado para profesores y estudiantes.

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