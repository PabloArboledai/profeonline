# Guía de Contribución 🤝

¡Gracias por tu interés en contribuir a ProfeOnline! Este documento proporciona las directrices y mejores prácticas para contribuir al proyecto.

## 📋 Tabla de Contenidos

- [Código de Conducta](#código-de-conducta)
- [Cómo Contribuir](#cómo-contribuir)
- [Configuración del Entorno de Desarrollo](#configuración-del-entorno-de-desarrollo)
- [Estándares de Código](#estándares-de-código)
- [Proceso de Pull Request](#proceso-de-pull-request)
- [Reportar Bugs](#reportar-bugs)
- [Sugerir Mejoras](#sugerir-mejoras)

## 📜 Código de Conducta

Este proyecto y todos sus participantes están gobernados por nuestro compromiso de mantener un ambiente acogedor, inclusivo y respetuoso para todos. Se espera que todos los contribuidores:

- Sean respetuosos y considerados con los demás
- Acepten críticas constructivas con gracia
- Se enfoquen en lo que es mejor para la comunidad
- Muestren empatía hacia otros miembros de la comunidad

## 🚀 Cómo Contribuir

### 1. Fork del Repositorio

Haz un fork del repositorio a tu cuenta de GitHub.

### 2. Clona tu Fork

```bash
git clone https://github.com/TU_USUARIO/profeonline.git
cd profeonline
```

### 3. Crea una Rama

```bash
git checkout -b feature/mi-nueva-funcionalidad
# o
git checkout -b fix/arreglo-de-bug
```

### 4. Realiza tus Cambios

Implementa tu funcionalidad o corrección de bug.

### 5. Commit de tus Cambios

```bash
git add .
git commit -m "feat: añadir nueva funcionalidad X"
```

### 6. Push a tu Fork

```bash
git push origin feature/mi-nueva-funcionalidad
```

### 7. Abre un Pull Request

Ve al repositorio original y abre un Pull Request desde tu rama.

## ⚙️ Configuración del Entorno de Desarrollo

### Frontend

1. Asegúrate de tener instalado Node.js 18+ y npm 9+

2. Instala las dependencias:
```bash
cd frontend
npm install
```

3. Inicia el servidor de desarrollo:
```bash
npm run dev
```

4. Ejecuta los tests para verificar que todo funciona:
```bash
npm run test
```

### Telegram Bot

1. Instala Python 3.11+

2. Instala las dependencias:
```bash
cd telegram-bot
pip install -r requirements.txt
```

3. Configura las variables de entorno (ver `.env.example`)

4. Ejecuta el bot:
```bash
python main.py
```

## 📝 Estándares de Código

### Estilo de Código

- Usamos **ESLint** y **Prettier** para mantener un estilo consistente (frontend)
- Usamos **Black** y **flake8** para Python (telegram-bot)
- Ejecuta `npm run lint` antes de hacer commit
- Ejecuta `npm run format` para formatear el código automáticamente

### Convención de Commits

Seguimos la convención de [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - Nueva funcionalidad
- `fix:` - Corrección de bug
- `docs:` - Cambios en documentación
- `style:` - Cambios de formato (no afectan la lógica)
- `refactor:` - Refactorización de código
- `test:` - Añadir o modificar tests
- `chore:` - Tareas de mantenimiento

**Ejemplos:**
```
feat: añadir página de perfil de profesor
fix: corregir error en la búsqueda de tutores
docs: actualizar README con nuevas instrucciones
```

### Nomenclatura

- **Componentes**: PascalCase (ej. `TeacherCard.tsx`)
- **Hooks**: camelCase con prefijo `use` (ej. `useTeachers.ts`)
- **Utilidades**: camelCase (ej. `formatDate.ts`)
- **Constantes**: UPPER_SNAKE_CASE (ej. `MAX_RESULTS`)
- **Tipos/Interfaces**: PascalCase con prefijo `I` para interfaces (ej. `ITeacher`)

### Estructura de Componentes

```tsx
// Imports
import React from 'react';
import { useNavigate } from 'react-router-dom';

// Types
interface Props {
  name: string;
  onSubmit: () => void;
}

// Component
export const MyComponent: React.FC<Props> = ({ name, onSubmit }) => {
  // Hooks
  const navigate = useNavigate();

  // Handlers
  const handleClick = () => {
    onSubmit();
  };

  // Render
  return (
    <div>
      <h1>{name}</h1>
      <button onClick={handleClick}>Submit</button>
    </div>
  );
};
```

## 🔄 Proceso de Pull Request

1. **Asegúrate de que tu código pasa los tests**: `npm run test`
2. **Ejecuta el linter**: `npm run lint`
3. **Actualiza la documentación** si es necesario
4. **Describe claramente** los cambios en el PR
5. **Referencia los issues relacionados** usando `#numero-del-issue`
6. **Espera la revisión** de al menos un mantenedor

### Checklist del PR

- [ ] Mi código sigue los estándares de estilo del proyecto
- [ ] He realizado una auto-revisión de mi código
- [ ] He comentado mi código donde es necesario
- [ ] He actualizado la documentación correspondiente
- [ ] Mis cambios no generan nuevas advertencias
- [ ] He añadido tests que prueban que mi cambio funciona
- [ ] Los tests existentes pasan localmente

## 🐛 Reportar Bugs

Usa la plantilla de issues para reportar bugs:

1. **Describe el bug**: Explicación clara del problema
2. **Pasos para reproducir**: Lista numerada de pasos
3. **Comportamiento esperado**: Qué debería pasar
4. **Capturas de pantalla**: Si aplica
5. **Entorno**: Navegador, SO, versión de Node, etc.

## 💡 Sugerir Mejoras

Para sugerir nuevas funcionalidades:

1. **Busca primero**: Verifica que no exista un issue similar
2. **Describe la mejora**: Explicación detallada
3. **Justifica**: Por qué sería útil esta funcionalidad
4. **Propón implementación**: Si tienes ideas de cómo hacerlo

---

¡Gracias por contribuir a ProfeOnline! 🎉
