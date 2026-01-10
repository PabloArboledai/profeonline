# 🚀 Guía Completa de Deployment

Esta guía detallada te ayudará a desplegar el sistema Telegram Bot + Dashboard en cualquiera de las plataformas soportadas.

## 📋 Prerrequisitos

Antes de comenzar, necesitas tener:

1. **Token de Telegram Bot** (de @BotFather)
2. **GitHub Personal Access Token** (con permisos de `repo`)
3. **Git** instalado en tu computadora
4. Cuenta en la plataforma donde quieras deployar

### Cómo obtener el GitHub PAT:

1. Ve a https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Selecciona estos scopes:
   - `repo` (full control)
   - `workflow`
4. Click "Generate token"
5. **Copia y guarda el token** (solo se muestra una vez)

---

## 🔵 Opción 1: Fly.io (Recomendado - Sin tarjeta)

### Ventajas:
- ✅ Free tier generoso
- ✅ No requiere tarjeta de crédito para empezar
- ✅ Deploy rápido con CLI
- ✅ Soporte para Docker

### Paso a paso:

```bash
# 1. Instala flyctl (CLI de Fly.io)
# En macOS/Linux:
curl -L https://fly.io/install.sh | sh

# En Windows (PowerShell):
powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"

# 2. Agrega flyctl al PATH (si es necesario)
export FLYCTL_INSTALL="/home/$USER/.fly"
export PATH="$FLYCTL_INSTALL/bin:$PATH"

# 3. Inicia sesión (puedes usar tu cuenta de GitHub)
fly auth signup
# o si ya tienes cuenta:
fly auth login

# 4. Clona el repositorio
git clone https://github.com/PabloArboledai/profeonline
cd profeonline

# 5. Lanza la app (Fly detectará fly.toml automáticamente)
fly launch --no-deploy
# Cuando pregunte por el nombre, elige uno único
# Cuando pregunte por la región, elige la más cercana a ti

# 6. Configura los secrets (variables de entorno)
fly secrets set TELEGRAM_BOT_TOKEN="TU_TOKEN_DE_TELEGRAM"
fly secrets set GITHUB_PAT="TU_GITHUB_PAT"
fly secrets set GITHUB_REPO="PabloArboledai/profeonline"

# 7. Despliega
fly deploy

# 8. Verifica el estado
fly status
fly logs
```

### Para desplegar el Dashboard también:

```bash
# Desde la carpeta del proyecto
cd dashboard

# Crea otra app para el dashboard
fly launch --no-deploy --name mi-dashboard

# Despliega
fly deploy
```

---

## 🟢 Opción 2: Koyeb (Sin tarjeta)

### Ventajas:
- ✅ Free tier sin tarjeta
- ✅ Deploy desde GitHub muy fácil
- ✅ Interfaz web intuitiva

### Paso a paso:

1. **Crea cuenta en Koyeb:**
   - Ve a https://app.koyeb.com/auth/signup
   - Regístrate con GitHub (recomendado)

2. **Crea una nueva app:**
   - Click en "Create App"
   - Selecciona "GitHub"
   - Autoriza Koyeb a acceder a tus repos

3. **Configura el servicio:**
   - Repository: `PabloArboledai/profeonline`
   - Branch: `main` o `copilot/create-telegram-bot-integration-again`
   - Root directory: `telegram-bot`
   - Builder: Docker
   - Instance type: nano (gratis)

4. **Agrega variables de entorno:**
   ```
   TELEGRAM_BOT_TOKEN = tu_token
   GITHUB_PAT = tu_github_pat
   GITHUB_REPO = PabloArboledai/profeonline
   ```

5. **Click "Deploy"**

6. **Espera 2-3 minutos** a que se construya y despliegue

---

## 🟣 Opción 3: Railway ($5 crédito gratis/mes)

### Ventajas:
- ✅ $5 de crédito gratis al mes
- ✅ Deploy automático al hacer push
- ✅ Base de datos incluida si la necesitas

### Paso a paso:

1. **Crea cuenta en Railway:**
   - Ve a https://railway.app
   - Click "Login with GitHub"

2. **Crea nuevo proyecto:**
   - Click "New Project"
   - Selecciona "Deploy from GitHub repo"
   - Busca y selecciona `profeonline`

3. **Configura el servicio:**
   - Railway detectará `railway.json` automáticamente
   - Ve a la pestaña "Variables"

4. **Agrega variables de entorno:**
   - Click "New Variable" para cada una:
   ```
   TELEGRAM_BOT_TOKEN = tu_token
   GITHUB_PAT = tu_github_pat
   GITHUB_REPO = PabloArboledai/profeonline
   ```

5. **El deploy inicia automáticamente**

6. **Verifica los logs:**
   - Click en el servicio
   - Ve a "Deployments" → logs

---

## 🟠 Opción 4: Render (Requiere tarjeta)

### Ventajas:
- ✅ Free tier con 750 horas/mes
- ✅ Blueprints para deploy fácil
- ⚠️ Requiere tarjeta (no cobra si usas free tier)

### Paso a paso:

1. **Crea cuenta en Render:**
   - Ve a https://render.com
   - Regístrate con GitHub

2. **Usa el Blueprint:**
   - Ve a https://dashboard.render.com/blueprints
   - Click "New Blueprint Instance"
   - Conecta el repo `profeonline`
   - Render detectará `render.yaml`

3. **Configura los secrets:**
   ```
   TELEGRAM_BOT_TOKEN = tu_token
   GITHUB_PAT = tu_github_pat
   ```

4. **Click "Apply"**

---

## 🔴 Opción 5: Heroku (Requiere tarjeta)

### Paso a paso:

```bash
# 1. Instala Heroku CLI
# macOS:
brew tap heroku/brew && brew install heroku

# Ubuntu/Debian:
curl https://cli-assets.heroku.com/install.sh | sh

# 2. Login
heroku login

# 3. Clona y entra al repo
git clone https://github.com/PabloArboledai/profeonline
cd profeonline

# 4. Crea la app
heroku create mi-telegram-bot

# 5. Configura variables
heroku config:set TELEGRAM_BOT_TOKEN="tu_token"
heroku config:set GITHUB_PAT="tu_github_pat"
heroku config:set GITHUB_REPO="PabloArboledai/profeonline"

# 6. Despliega
git push heroku main
# o
git push heroku copilot/create-telegram-bot-integration-again:main

# 7. Escala el worker
heroku ps:scale worker=1

# 8. Ver logs
heroku logs --tail
```

---

## 🐳 Opción 6: Docker Compose (Self-hosted)

### Para VPS propio o computadora local

```bash
# 1. Clona el repo
git clone https://github.com/PabloArboledai/profeonline
cd profeonline

# 2. Crea archivo .env
cat > .env << EOF
TELEGRAM_BOT_TOKEN=tu_token_aqui
GITHUB_PAT=tu_github_pat_aqui
GITHUB_REPO=PabloArboledai/profeonline
EOF

# 3. Construye y ejecuta
docker-compose up -d

# 4. Ver logs
docker-compose logs -f

# 5. Detener
docker-compose down
```

### En un VPS barato (DigitalOcean, Vultr, Hetzner):

```bash
# 1. Conecta por SSH a tu VPS
ssh root@tu-ip

# 2. Instala Docker
curl -fsSL https://get.docker.com | sh

# 3. Instala Docker Compose
apt install docker-compose -y

# 4. Clona el repo
git clone https://github.com/PabloArboledai/profeonline
cd profeonline

# 5. Crea .env con tus tokens
nano .env

# 6. Ejecuta
docker-compose up -d
```

---

## 🖥️ Opción 7: Ejecución Local (Para pruebas)

### Solo el Bot de Telegram:

```bash
# 1. Clona el repo
git clone https://github.com/PabloArboledai/profeonline
cd profeonline/telegram-bot

# 2. Crea entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate  # Windows

# 3. Instala dependencias
pip install -r requirements.txt

# 4. Configura variables de entorno
export TELEGRAM_BOT_TOKEN="tu_token"
export GITHUB_PAT="tu_github_pat"
export GITHUB_REPO="PabloArboledai/profeonline"

# 5. Ejecuta
python src/bot.py
```

### El Dashboard:

```bash
# En otra terminal
cd profeonline/dashboard

# Activa entorno virtual
source venv/bin/activate

# Instala dependencias
pip install -r requirements.txt

# Ejecuta
python app.py

# Abre http://localhost:5000
```

---

## ✅ Verificación del Deployment

Una vez desplegado, verifica que todo funciona:

1. **Abre Telegram** y busca tu bot
2. **Envía `/start`** - Debe responder con mensaje de bienvenida
3. **Envía `/status`** - Debe mostrar estado del sistema
4. **Envía `/copilot Hola`** - Debe crear un issue en GitHub

### Si algo no funciona:

1. **Revisa los logs** de la plataforma
2. **Verifica las variables de entorno** estén configuradas
3. **Confirma que el token del bot** no esté revocado
4. **Revisa que el GITHUB_PAT** tenga permisos correctos

---

## 🔐 Seguridad

### ⚠️ IMPORTANTE:

1. **NUNCA compartas tokens en comentarios públicos** de GitHub
2. **Revoca inmediatamente** cualquier token expuesto
3. **Usa solo las secciones de Secrets/Variables** de cada plataforma
4. **Genera tokens nuevos** si sospechas que fueron comprometidos

### Cómo revocar tokens:

- **Telegram Bot:** Envía `/revoke` a @BotFather
- **GitHub PAT:** https://github.com/settings/tokens → Delete
- **Railway:** https://railway.app/account/tokens
- **Render:** https://dashboard.render.com/settings
- **Fly.io:** `fly auth logout` y genera nuevo

---

## 📞 Soporte

Si tienes problemas:

1. Revisa los logs de la plataforma
2. Abre un Issue en el repositorio
3. Comenta en el PR con `@copilot` seguido de tu pregunta

---

*Última actualización: Enero 2026*
