"""
Dashboard Application for Telegram-Copilot Bot Management
==========================================================
A web-based control panel to manage Telegram bots, configure hosting platforms,
view conversation history, and interact with GitHub Copilot agents.

Phase 3 Features:
- GitHub OAuth authentication
- Pull Requests view and management
- Integrated code editor for quick reviews
- Usage metrics and response time tracking
"""

import os
import json
import sqlite3
import threading
import secrets
import hashlib
import time
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, g
from flask_socketio import SocketIO, emit
import requests

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('DASHBOARD_SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# GitHub OAuth Configuration
GITHUB_CLIENT_ID = os.environ.get('GITHUB_CLIENT_ID', '')
GITHUB_CLIENT_SECRET = os.environ.get('GITHUB_CLIENT_SECRET', '')
GITHUB_OAUTH_CALLBACK = os.environ.get('GITHUB_OAUTH_CALLBACK', 'http://localhost:5000/auth/github/callback')

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), 'dashboard.db')

# =============================================================================
# Database Setup
# =============================================================================

def init_db():
    """Initialize SQLite database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Configuration table for API keys and settings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT UNIQUE NOT NULL,
            value TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Conversation history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL,
            chat_id TEXT NOT NULL,
            user_id TEXT,
            username TEXT,
            message_type TEXT NOT NULL,
            content TEXT NOT NULL,
            direction TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            metadata TEXT
        )
    ''')
    
    # Copilot requests tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS copilot_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_number INTEGER,
            telegram_chat_id TEXT,
            request_content TEXT NOT NULL,
            response_content TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            responded_at TIMESTAMP
        )
    ''')
    
    # Hosting platforms configuration
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hosting_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT UNIQUE NOT NULL,
            enabled BOOLEAN DEFAULT 0,
            config_data TEXT,
            last_deploy TIMESTAMP
        )
    ''')
    
    # Users table for GitHub OAuth
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            github_id INTEGER UNIQUE,
            username TEXT NOT NULL,
            email TEXT,
            avatar_url TEXT,
            access_token TEXT,
            refresh_token TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    
    # Metrics tracking table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_type TEXT NOT NULL,
            metric_name TEXT NOT NULL,
            metric_value REAL,
            metadata TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Code snippets for review
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS code_snippets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            language TEXT DEFAULT 'python',
            code TEXT NOT NULL,
            review_status TEXT DEFAULT 'pending',
            review_content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reviewed_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_config(key, default=None):
    """Get configuration value."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM config WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    return row['value'] if row else default

def set_config(key, value):
    """Set configuration value."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO config (key, value, updated_at) 
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = CURRENT_TIMESTAMP
    ''', (key, value, value))
    conn.commit()
    conn.close()

# =============================================================================
# Authentication Decorator
# =============================================================================

def login_required(f):
    """Decorator to require authentication for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Allow bypass if no OAuth is configured (development mode)
        if not GITHUB_CLIENT_ID or not GITHUB_CLIENT_SECRET:
            return f(*args, **kwargs)
        
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get the current logged-in user."""
    if 'user_id' not in session:
        return None
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

# =============================================================================
# Routes - Authentication
# =============================================================================

@app.route('/login')
def login():
    """Login page with GitHub OAuth."""
    if not GITHUB_CLIENT_ID:
        # Development mode - auto-login
        session['user_id'] = 1
        session['username'] = 'Developer'
        return redirect(url_for('index'))
    
    return render_template('login.html')

@app.route('/auth/github')
def github_auth():
    """Initiate GitHub OAuth flow."""
    if not GITHUB_CLIENT_ID:
        return redirect(url_for('index'))
    
    # Generate state for CSRF protection
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state
    
    auth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={GITHUB_CLIENT_ID}"
        f"&redirect_uri={GITHUB_OAUTH_CALLBACK}"
        f"&scope=repo,user"
        f"&state={state}"
    )
    
    return redirect(auth_url)

@app.route('/auth/github/callback')
def github_callback():
    """Handle GitHub OAuth callback."""
    code = request.args.get('code')
    state = request.args.get('state')
    
    # Verify state for CSRF protection
    if state != session.get('oauth_state'):
        return jsonify({'error': 'Invalid state parameter'}), 400
    
    # Exchange code for access token
    token_response = requests.post(
        'https://github.com/login/oauth/access_token',
        headers={'Accept': 'application/json'},
        data={
            'client_id': GITHUB_CLIENT_ID,
            'client_secret': GITHUB_CLIENT_SECRET,
            'code': code,
            'redirect_uri': GITHUB_OAUTH_CALLBACK
        }
    )
    
    token_data = token_response.json()
    access_token = token_data.get('access_token')
    
    if not access_token:
        return jsonify({'error': 'Failed to get access token'}), 400
    
    # Get user info from GitHub
    user_response = requests.get(
        'https://api.github.com/user',
        headers={
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
    )
    
    github_user = user_response.json()
    
    # Store or update user in database
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO users (github_id, username, email, avatar_url, access_token, last_login)
        VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(github_id) DO UPDATE SET 
            username = ?, email = ?, avatar_url = ?, access_token = ?, last_login = CURRENT_TIMESTAMP
    ''', (
        github_user['id'],
        github_user['login'],
        github_user.get('email', ''),
        github_user.get('avatar_url', ''),
        access_token,
        github_user['login'],
        github_user.get('email', ''),
        github_user.get('avatar_url', ''),
        access_token
    ))
    
    conn.commit()
    
    # Get user ID
    cursor.execute('SELECT id FROM users WHERE github_id = ?', (github_user['id'],))
    user = cursor.fetchone()
    conn.close()
    
    # Set session
    session.permanent = True
    session['user_id'] = user['id']
    session['username'] = github_user['login']
    session['avatar_url'] = github_user.get('avatar_url', '')
    session['github_access_token'] = access_token
    
    # Store token as config for GitHub API access
    set_config('github_pat', access_token)
    
    # Track metric
    track_metric('auth', 'github_login', 1, {'username': github_user['login']})
    
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """Logout and clear session."""
    session.clear()
    return redirect(url_for('login'))

# =============================================================================
# Routes - Main Pages
# =============================================================================

@app.route('/')
@login_required
def index():
    """Main dashboard page."""
    user = get_current_user()
    return render_template('index.html', user=user)

@app.route('/settings')
@login_required
def settings():
    """Settings and configuration page."""
    user = get_current_user()
    return render_template('settings.html', user=user)

@app.route('/conversations')
@login_required
def conversations():
    """Conversation history page."""
    user = get_current_user()
    return render_template('conversations.html', user=user)

@app.route('/deploy')
@login_required
def deploy():
    """Deployment configuration page."""
    user = get_current_user()
    return render_template('deploy.html', user=user)

@app.route('/pull-requests')
@login_required
def pull_requests():
    """Pull Requests management page."""
    user = get_current_user()
    return render_template('pull_requests.html', user=user)

@app.route('/code-editor')
@login_required
def code_editor():
    """Integrated code editor page."""
    user = get_current_user()
    return render_template('code_editor.html', user=user)

@app.route('/metrics')
@login_required
def metrics():
    """Usage metrics and analytics page."""
    user = get_current_user()
    return render_template('metrics.html', user=user)

# =============================================================================
# Helper Functions - Metrics Tracking
# =============================================================================

def track_metric(metric_type, metric_name, value, metadata=None):
    """Track a metric for analytics."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO metrics (metric_type, metric_name, metric_value, metadata)
        VALUES (?, ?, ?, ?)
    ''', (metric_type, metric_name, value, json.dumps(metadata or {})))
    conn.commit()
    conn.close()

# =============================================================================
# API Routes - Configuration
# =============================================================================

@app.route('/api/config', methods=['GET'])
def api_get_config():
    """Get all configuration (masks sensitive values)."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT key, value FROM config')
    rows = cursor.fetchall()
    conn.close()
    
    config = {}
    sensitive_keys = ['telegram_bot_token', 'github_pat', 'openai_api_key', 
                      'anthropic_api_key', 'railway_token', 'render_api_key',
                      'fly_api_token', 'koyeb_api_key']
    
    for row in rows:
        key = row['key']
        value = row['value']
        # Mask sensitive values
        if key.lower() in sensitive_keys and value:
            config[key] = value[:8] + '...' + value[-4:] if len(value) > 12 else '****'
        else:
            config[key] = value
    
    return jsonify(config)

@app.route('/api/config', methods=['POST'])
def api_set_config():
    """Update configuration values."""
    data = request.json
    for key, value in data.items():
        if value:  # Only update non-empty values
            set_config(key, value)
    return jsonify({'status': 'success'})

@app.route('/api/config/<key>', methods=['DELETE'])
def api_delete_config(key):
    """Delete a configuration value."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM config WHERE key = ?', (key,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'deleted'})

# =============================================================================
# API Routes - Conversations
# =============================================================================

@app.route('/api/conversations', methods=['GET'])
def api_get_conversations():
    """Get conversation history with pagination."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    platform = request.args.get('platform')
    
    conn = get_db()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM conversations'
    params = []
    
    if platform:
        query += ' WHERE platform = ?'
        params.append(platform)
    
    query += ' ORDER BY timestamp DESC LIMIT ? OFFSET ?'
    params.extend([per_page, (page - 1) * per_page])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in rows])

@app.route('/api/conversations', methods=['POST'])
def api_add_conversation():
    """Add a new conversation message."""
    data = request.json
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO conversations 
        (platform, chat_id, user_id, username, message_type, content, direction, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get('platform', 'telegram'),
        data.get('chat_id'),
        data.get('user_id'),
        data.get('username'),
        data.get('message_type', 'text'),
        data['content'],
        data.get('direction', 'incoming'),
        json.dumps(data.get('metadata', {}))
    ))
    conn.commit()
    
    # Get the inserted message
    msg_id = cursor.lastrowid
    cursor.execute('SELECT * FROM conversations WHERE id = ?', (msg_id,))
    msg = dict(cursor.fetchone())
    conn.close()
    
    # Emit to connected clients via WebSocket
    socketio.emit('new_message', msg)
    
    return jsonify(msg)

# =============================================================================
# API Routes - Copilot Bridge
# =============================================================================

@app.route('/api/copilot/send', methods=['POST'])
def api_send_to_copilot():
    """Send a message to GitHub Copilot via Issue creation."""
    data = request.json
    content = data.get('content')
    chat_id = data.get('chat_id', 'dashboard')
    
    github_pat = get_config('github_pat')
    github_repo = get_config('github_repo')
    
    if not github_pat or not github_repo:
        return jsonify({'error': 'GitHub PAT or repo not configured'}), 400
    
    # Create GitHub Issue
    headers = {
        'Authorization': f'Bearer {github_pat}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    issue_data = {
        'title': f'[Copilot Request] From Dashboard - {datetime.now().strftime("%Y-%m-%d %H:%M")}',
        'body': f'**Request from Dashboard**\n\nChat ID: {chat_id}\n\n---\n\n{content}\n\n---\n\n@copilot please help with this request.',
        'labels': ['copilot-request', 'dashboard']
    }
    
    try:
        owner, repo = github_repo.split('/')
        response = requests.post(
            f'https://api.github.com/repos/{owner}/{repo}/issues',
            headers=headers,
            json=issue_data
        )
        
        if response.status_code == 201:
            issue = response.json()
            
            # Save to database
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO copilot_requests 
                (issue_number, telegram_chat_id, request_content, status)
                VALUES (?, ?, ?, 'pending')
            ''', (issue['number'], chat_id, content))
            conn.commit()
            conn.close()
            
            # Log conversation
            api_add_conversation_internal({
                'platform': 'dashboard',
                'chat_id': chat_id,
                'content': content,
                'direction': 'outgoing',
                'metadata': {'issue_number': issue['number']}
            })
            
            # Emit via WebSocket
            socketio.emit('copilot_request_created', {
                'issue_number': issue['number'],
                'url': issue['html_url'],
                'content': content
            })
            
            return jsonify({
                'status': 'success',
                'issue_number': issue['number'],
                'url': issue['html_url']
            })
        else:
            return jsonify({'error': response.json()}), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def api_add_conversation_internal(data):
    """Internal function to add conversation without HTTP."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO conversations 
        (platform, chat_id, user_id, username, message_type, content, direction, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get('platform', 'telegram'),
        data.get('chat_id'),
        data.get('user_id'),
        data.get('username'),
        data.get('message_type', 'text'),
        data['content'],
        data.get('direction', 'incoming'),
        json.dumps(data.get('metadata', {}))
    ))
    conn.commit()
    conn.close()

@app.route('/api/copilot/requests', methods=['GET'])
def api_get_copilot_requests():
    """Get all Copilot requests."""
    status = request.args.get('status')
    
    conn = get_db()
    cursor = conn.cursor()
    
    if status:
        cursor.execute('SELECT * FROM copilot_requests WHERE status = ? ORDER BY created_at DESC', (status,))
    else:
        cursor.execute('SELECT * FROM copilot_requests ORDER BY created_at DESC')
    
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in rows])

@app.route('/api/copilot/response', methods=['POST'])
def api_copilot_response():
    """Receive Copilot response (called by GitHub Action)."""
    data = request.json
    issue_number = data.get('issue_number')
    response_content = data.get('response')
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE copilot_requests 
        SET response_content = ?, status = 'completed', responded_at = CURRENT_TIMESTAMP
        WHERE issue_number = ?
    ''', (response_content, issue_number))
    
    # Get the request info
    cursor.execute('SELECT * FROM copilot_requests WHERE issue_number = ?', (issue_number,))
    req = cursor.fetchone()
    conn.commit()
    conn.close()
    
    if req:
        # Log conversation
        api_add_conversation_internal({
            'platform': 'copilot',
            'chat_id': req['telegram_chat_id'],
            'content': response_content,
            'direction': 'incoming',
            'metadata': {'issue_number': issue_number}
        })
        
        # Emit via WebSocket
        socketio.emit('copilot_response', {
            'issue_number': issue_number,
            'response': response_content,
            'chat_id': req['telegram_chat_id']
        })
    
    return jsonify({'status': 'success'})

# =============================================================================
# API Routes - Telegram Integration
# =============================================================================

@app.route('/api/telegram/send', methods=['POST'])
def api_send_telegram():
    """Send a message to Telegram."""
    data = request.json
    chat_id = data.get('chat_id')
    message = data.get('message')
    
    bot_token = get_config('telegram_bot_token')
    if not bot_token:
        return jsonify({'error': 'Telegram bot token not configured'}), 400
    
    try:
        response = requests.post(
            f'https://api.telegram.org/bot{bot_token}/sendMessage',
            json={
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
        )
        
        if response.status_code == 200:
            # Log conversation
            api_add_conversation_internal({
                'platform': 'telegram',
                'chat_id': chat_id,
                'content': message,
                'direction': 'outgoing'
            })
            
            return jsonify(response.json())
        else:
            return jsonify({'error': response.json()}), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/telegram/webhook', methods=['POST'])
def telegram_webhook():
    """Receive Telegram webhook updates."""
    data = request.json
    
    if 'message' in data:
        msg = data['message']
        chat_id = str(msg['chat']['id'])
        user = msg.get('from', {})
        text = msg.get('text', '')
        
        # Log conversation
        api_add_conversation_internal({
            'platform': 'telegram',
            'chat_id': chat_id,
            'user_id': str(user.get('id', '')),
            'username': user.get('username', user.get('first_name', 'Unknown')),
            'content': text,
            'direction': 'incoming',
            'metadata': {'message_id': msg.get('message_id')}
        })
        
        # Emit to dashboard
        socketio.emit('telegram_message', {
            'chat_id': chat_id,
            'username': user.get('username', user.get('first_name', 'Unknown')),
            'text': text,
            'timestamp': datetime.now().isoformat()
        })
        
        # Check if it's a copilot command
        if text.startswith('/copilot '):
            copilot_msg = text[9:]  # Remove '/copilot '
            # This would trigger the copilot bridge
            # For now, just acknowledge
    
    return jsonify({'ok': True})

# =============================================================================
# API Routes - Hosting Platforms
# =============================================================================

@app.route('/api/hosting', methods=['GET'])
def api_get_hosting():
    """Get hosting platform configurations."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM hosting_config')
    rows = cursor.fetchall()
    conn.close()
    
    # Default platforms
    platforms = {
        'fly': {'name': 'Fly.io', 'enabled': False, 'file': 'fly.toml', 'free_tier': True, 'requires_card': False},
        'railway': {'name': 'Railway', 'enabled': False, 'file': 'railway.json', 'free_tier': True, 'requires_card': False},
        'render': {'name': 'Render', 'enabled': False, 'file': 'render.yaml', 'free_tier': True, 'requires_card': True},
        'koyeb': {'name': 'Koyeb', 'enabled': False, 'file': 'koyeb.yaml', 'free_tier': True, 'requires_card': False},
        'heroku': {'name': 'Heroku', 'enabled': False, 'file': 'app.json', 'free_tier': False, 'requires_card': True},
        'docker': {'name': 'Docker (Self-hosted)', 'enabled': False, 'file': 'docker-compose.yml', 'free_tier': True, 'requires_card': False}
    }
    
    for row in rows:
        platform = row['platform']
        if platform in platforms:
            platforms[platform]['enabled'] = bool(row['enabled'])
            platforms[platform]['last_deploy'] = row['last_deploy']
            if row['config_data']:
                platforms[platform]['config'] = json.loads(row['config_data'])
    
    return jsonify(platforms)

@app.route('/api/hosting/<platform>', methods=['POST'])
def api_update_hosting(platform):
    """Update hosting platform configuration."""
    data = request.json
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO hosting_config (platform, enabled, config_data)
        VALUES (?, ?, ?)
        ON CONFLICT(platform) DO UPDATE SET enabled = ?, config_data = ?
    ''', (
        platform,
        data.get('enabled', False),
        json.dumps(data.get('config', {})),
        data.get('enabled', False),
        json.dumps(data.get('config', {}))
    ))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success'})

# =============================================================================
# API Routes - Statistics
# =============================================================================

@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    """Get dashboard statistics."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Total messages
    cursor.execute('SELECT COUNT(*) as count FROM conversations')
    total_messages = cursor.fetchone()['count']
    
    # Messages today
    cursor.execute('''
        SELECT COUNT(*) as count FROM conversations 
        WHERE DATE(timestamp) = DATE('now')
    ''')
    today_messages = cursor.fetchone()['count']
    
    # Pending copilot requests
    cursor.execute("SELECT COUNT(*) as count FROM copilot_requests WHERE status = 'pending'")
    pending_requests = cursor.fetchone()['count']
    
    # Completed copilot requests
    cursor.execute("SELECT COUNT(*) as count FROM copilot_requests WHERE status = 'completed'")
    completed_requests = cursor.fetchone()['count']
    
    conn.close()
    
    return jsonify({
        'total_messages': total_messages,
        'today_messages': today_messages,
        'pending_copilot_requests': pending_requests,
        'completed_copilot_requests': completed_requests
    })

# =============================================================================
# API Routes - Pull Requests (Phase 3)
# =============================================================================

@app.route('/api/pull-requests', methods=['GET'])
def api_get_pull_requests():
    """Get list of pull requests from GitHub."""
    github_pat = get_config('github_pat') or session.get('github_access_token')
    github_repo = get_config('github_repo')
    
    if not github_pat or not github_repo:
        return jsonify({'error': 'GitHub not configured'}), 400
    
    try:
        owner, repo = github_repo.split('/')
        headers = {
            'Authorization': f'Bearer {github_pat}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # Get pull requests
        state = request.args.get('state', 'open')
        response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/pulls',
            headers=headers,
            params={'state': state, 'per_page': 30}
        )
        
        if response.status_code == 200:
            prs = response.json()
            
            # Format for dashboard
            formatted_prs = []
            for pr in prs:
                formatted_prs.append({
                    'number': pr['number'],
                    'title': pr['title'],
                    'state': pr['state'],
                    'user': pr['user']['login'],
                    'user_avatar': pr['user']['avatar_url'],
                    'created_at': pr['created_at'],
                    'updated_at': pr['updated_at'],
                    'html_url': pr['html_url'],
                    'draft': pr.get('draft', False),
                    'mergeable_state': pr.get('mergeable_state'),
                    'labels': [{'name': l['name'], 'color': l['color']} for l in pr.get('labels', [])],
                    'head': pr['head']['ref'],
                    'base': pr['base']['ref'],
                    'additions': pr.get('additions', 0),
                    'deletions': pr.get('deletions', 0),
                    'changed_files': pr.get('changed_files', 0)
                })
            
            return jsonify(formatted_prs)
        else:
            return jsonify({'error': 'Failed to fetch PRs'}), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/pull-requests/<int:pr_number>', methods=['GET'])
def api_get_pull_request_detail(pr_number):
    """Get detailed information about a specific PR."""
    github_pat = get_config('github_pat') or session.get('github_access_token')
    github_repo = get_config('github_repo')
    
    if not github_pat or not github_repo:
        return jsonify({'error': 'GitHub not configured'}), 400
    
    try:
        owner, repo = github_repo.split('/')
        headers = {
            'Authorization': f'Bearer {github_pat}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # Get PR details
        pr_response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}',
            headers=headers
        )
        
        if pr_response.status_code != 200:
            return jsonify({'error': 'PR not found'}), 404
        
        pr = pr_response.json()
        
        # Get PR files
        files_response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files',
            headers=headers
        )
        files = files_response.json() if files_response.status_code == 200 else []
        
        # Get PR comments
        comments_response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/comments',
            headers=headers
        )
        comments = comments_response.json() if comments_response.status_code == 200 else []
        
        # Get PR reviews
        reviews_response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/reviews',
            headers=headers
        )
        reviews = reviews_response.json() if reviews_response.status_code == 200 else []
        
        # Get commit status (CI)
        status_response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/commits/{pr["head"]["sha"]}/status',
            headers=headers
        )
        status = status_response.json() if status_response.status_code == 200 else {}
        
        return jsonify({
            'pr': {
                'number': pr['number'],
                'title': pr['title'],
                'body': pr.get('body', ''),
                'state': pr['state'],
                'user': pr['user']['login'],
                'user_avatar': pr['user']['avatar_url'],
                'created_at': pr['created_at'],
                'updated_at': pr['updated_at'],
                'merged_at': pr.get('merged_at'),
                'html_url': pr['html_url'],
                'diff_url': pr['diff_url'],
                'draft': pr.get('draft', False),
                'mergeable': pr.get('mergeable'),
                'mergeable_state': pr.get('mergeable_state'),
                'labels': [{'name': l['name'], 'color': l['color']} for l in pr.get('labels', [])],
                'head': pr['head']['ref'],
                'base': pr['base']['ref'],
                'additions': pr.get('additions', 0),
                'deletions': pr.get('deletions', 0),
                'changed_files': pr.get('changed_files', 0),
                'commits': pr.get('commits', 0)
            },
            'files': [{
                'filename': f['filename'],
                'status': f['status'],
                'additions': f['additions'],
                'deletions': f['deletions'],
                'patch': f.get('patch', '')
            } for f in files],
            'comments': [{
                'id': c['id'],
                'user': c['user']['login'],
                'body': c['body'],
                'created_at': c['created_at'],
                'path': c.get('path'),
                'line': c.get('line')
            } for c in comments],
            'reviews': [{
                'id': r['id'],
                'user': r['user']['login'],
                'state': r['state'],
                'body': r.get('body', ''),
                'submitted_at': r.get('submitted_at')
            } for r in reviews],
            'ci_status': {
                'state': status.get('state', 'unknown'),
                'statuses': [{
                    'context': s['context'],
                    'state': s['state'],
                    'description': s.get('description', ''),
                    'target_url': s.get('target_url')
                } for s in status.get('statuses', [])]
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/pull-requests/<int:pr_number>/review', methods=['POST'])
def api_create_pr_review(pr_number):
    """Create a review on a PR."""
    github_pat = get_config('github_pat') or session.get('github_access_token')
    github_repo = get_config('github_repo')
    
    if not github_pat or not github_repo:
        return jsonify({'error': 'GitHub not configured'}), 400
    
    data = request.json
    event = data.get('event', 'COMMENT')  # APPROVE, REQUEST_CHANGES, COMMENT
    body = data.get('body', '')
    
    try:
        owner, repo = github_repo.split('/')
        headers = {
            'Authorization': f'Bearer {github_pat}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        response = requests.post(
            f'https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/reviews',
            headers=headers,
            json={'event': event, 'body': body}
        )
        
        if response.status_code == 200:
            track_metric('pr', 'review_created', 1, {'pr_number': pr_number, 'event': event})
            return jsonify(response.json())
        else:
            return jsonify({'error': response.json()}), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =============================================================================
# API Routes - Code Editor (Phase 3)
# =============================================================================

@app.route('/api/code-snippets', methods=['GET'])
def api_get_code_snippets():
    """Get all code snippets for review."""
    conn = get_db()
    cursor = conn.cursor()
    
    status = request.args.get('status')
    if status:
        cursor.execute('SELECT * FROM code_snippets WHERE review_status = ? ORDER BY created_at DESC', (status,))
    else:
        cursor.execute('SELECT * FROM code_snippets ORDER BY created_at DESC')
    
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in rows])

@app.route('/api/code-snippets', methods=['POST'])
def api_create_code_snippet():
    """Create a new code snippet for Copilot review."""
    data = request.json
    user_id = session.get('user_id', 1)
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO code_snippets (user_id, title, language, code, review_status)
        VALUES (?, ?, ?, ?, 'pending')
    ''', (
        user_id,
        data.get('title', 'Code Review'),
        data.get('language', 'python'),
        data['code']
    ))
    
    snippet_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Also create a Copilot request for review
    github_pat = get_config('github_pat')
    github_repo = get_config('github_repo')
    
    if github_pat and github_repo:
        headers = {
            'Authorization': f'Bearer {github_pat}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        code_content = data['code']
        language = data.get('language', 'python')
        
        issue_body = f"""**Code Review Request from Dashboard**

**Title:** {data.get('title', 'Code Review')}
**Language:** {language}

```{language}
{code_content}
```

---

@copilot Please review this code and provide:
1. Code quality assessment
2. Potential bugs or issues
3. Performance improvements
4. Best practices suggestions
5. Refactoring recommendations
"""
        
        issue_data = {
            'title': f'[Code Review] {data.get("title", "Code snippet")} - #{snippet_id}',
            'body': issue_body,
            'labels': ['copilot-request', 'code-review']
        }
        
        try:
            owner, repo = github_repo.split('/')
            response = requests.post(
                f'https://api.github.com/repos/{owner}/{repo}/issues',
                headers=headers,
                json=issue_data
            )
            
            if response.status_code == 201:
                issue = response.json()
                # Update snippet with issue number
                conn = get_db()
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE code_snippets SET review_content = ? WHERE id = ?
                ''', (f'Issue #{issue["number"]} created', snippet_id))
                conn.commit()
                conn.close()
                
                track_metric('code_review', 'snippet_created', 1, {'snippet_id': snippet_id})
                
                return jsonify({
                    'snippet_id': snippet_id,
                    'issue_number': issue['number'],
                    'issue_url': issue['html_url']
                })
        except Exception as e:
            pass
    
    return jsonify({'snippet_id': snippet_id})

@app.route('/api/code-snippets/<int:snippet_id>', methods=['GET'])
def api_get_code_snippet(snippet_id):
    """Get a specific code snippet."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM code_snippets WHERE id = ?', (snippet_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return jsonify(dict(row))
    return jsonify({'error': 'Snippet not found'}), 404

@app.route('/api/code-snippets/<int:snippet_id>/review', methods=['POST'])
def api_update_snippet_review(snippet_id):
    """Update the review for a code snippet (called by webhook)."""
    data = request.json
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE code_snippets 
        SET review_content = ?, review_status = 'completed', reviewed_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (data.get('review'), snippet_id))
    conn.commit()
    conn.close()
    
    # Emit via WebSocket
    socketio.emit('code_review_completed', {
        'snippet_id': snippet_id,
        'review': data.get('review')
    })
    
    return jsonify({'status': 'success'})

@app.route('/api/file-content', methods=['GET'])
def api_get_file_content():
    """Get file content from GitHub repository."""
    github_pat = get_config('github_pat') or session.get('github_access_token')
    github_repo = get_config('github_repo')
    file_path = request.args.get('path')
    ref = request.args.get('ref', 'main')
    
    if not github_pat or not github_repo or not file_path:
        return jsonify({'error': 'Missing parameters'}), 400
    
    try:
        owner, repo = github_repo.split('/')
        headers = {
            'Authorization': f'Bearer {github_pat}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        response = requests.get(
            f'https://api.github.com/repos/{owner}/{repo}/contents/{file_path}',
            headers=headers,
            params={'ref': ref}
        )
        
        if response.status_code == 200:
            file_data = response.json()
            import base64
            content = base64.b64decode(file_data['content']).decode('utf-8')
            return jsonify({
                'name': file_data['name'],
                'path': file_data['path'],
                'content': content,
                'sha': file_data['sha'],
                'size': file_data['size']
            })
        else:
            return jsonify({'error': 'File not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/file-content', methods=['PUT'])
def api_update_file_content():
    """Update file content in GitHub repository."""
    github_pat = get_config('github_pat') or session.get('github_access_token')
    github_repo = get_config('github_repo')
    
    if not github_pat or not github_repo:
        return jsonify({'error': 'GitHub not configured'}), 400
    
    data = request.json
    file_path = data.get('path')
    content = data.get('content')
    sha = data.get('sha')
    message = data.get('message', f'Update {file_path} via Dashboard')
    branch = data.get('branch', 'main')
    
    try:
        owner, repo = github_repo.split('/')
        headers = {
            'Authorization': f'Bearer {github_pat}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        import base64
        encoded_content = base64.b64encode(content.encode('utf-8')).decode('utf-8')
        
        response = requests.put(
            f'https://api.github.com/repos/{owner}/{repo}/contents/{file_path}',
            headers=headers,
            json={
                'message': message,
                'content': encoded_content,
                'sha': sha,
                'branch': branch
            }
        )
        
        if response.status_code == 200:
            track_metric('code_editor', 'file_updated', 1, {'path': file_path})
            return jsonify(response.json())
        else:
            return jsonify({'error': response.json()}), response.status_code
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =============================================================================
# API Routes - Metrics (Phase 3)
# =============================================================================

@app.route('/api/metrics', methods=['GET'])
def api_get_metrics():
    """Get usage metrics and analytics."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Time range
    days = request.args.get('days', 7, type=int)
    
    # Get metrics summary
    cursor.execute('''
        SELECT metric_type, metric_name, 
               SUM(metric_value) as total,
               AVG(metric_value) as average,
               COUNT(*) as count
        FROM metrics
        WHERE timestamp >= datetime('now', ? || ' days')
        GROUP BY metric_type, metric_name
    ''', (f'-{days}',))
    
    summary = {}
    for row in cursor.fetchall():
        if row['metric_type'] not in summary:
            summary[row['metric_type']] = {}
        summary[row['metric_type']][row['metric_name']] = {
            'total': row['total'],
            'average': row['average'],
            'count': row['count']
        }
    
    # Get daily metrics for charts
    cursor.execute('''
        SELECT DATE(timestamp) as date, metric_type, metric_name, 
               SUM(metric_value) as total
        FROM metrics
        WHERE timestamp >= datetime('now', ? || ' days')
        GROUP BY DATE(timestamp), metric_type, metric_name
        ORDER BY date
    ''', (f'-{days}',))
    
    daily = {}
    for row in cursor.fetchall():
        date = row['date']
        if date not in daily:
            daily[date] = {}
        key = f"{row['metric_type']}_{row['metric_name']}"
        daily[date][key] = row['total']
    
    # Get copilot response times
    cursor.execute('''
        SELECT 
            AVG(
                CAST((julianday(responded_at) - julianday(created_at)) * 24 * 60 AS REAL)
            ) as avg_response_minutes,
            MIN(
                CAST((julianday(responded_at) - julianday(created_at)) * 24 * 60 AS REAL)
            ) as min_response_minutes,
            MAX(
                CAST((julianday(responded_at) - julianday(created_at)) * 24 * 60 AS REAL)
            ) as max_response_minutes,
            COUNT(*) as total_responses
        FROM copilot_requests
        WHERE status = 'completed' AND responded_at IS NOT NULL
        AND created_at >= datetime('now', ? || ' days')
    ''', (f'-{days}',))
    
    response_times = dict(cursor.fetchone())
    
    # Get message counts by platform
    cursor.execute('''
        SELECT platform, COUNT(*) as count
        FROM conversations
        WHERE timestamp >= datetime('now', ? || ' days')
        GROUP BY platform
    ''', (f'-{days}',))
    
    messages_by_platform = {}
    for row in cursor.fetchall():
        messages_by_platform[row['platform']] = row['count']
    
    # Get hourly distribution
    cursor.execute('''
        SELECT strftime('%H', timestamp) as hour, COUNT(*) as count
        FROM conversations
        WHERE timestamp >= datetime('now', ? || ' days')
        GROUP BY hour
        ORDER BY hour
    ''', (f'-{days}',))
    
    hourly_distribution = {f"{i:02d}": 0 for i in range(24)}
    for row in cursor.fetchall():
        hourly_distribution[row['hour']] = row['count']
    
    conn.close()
    
    return jsonify({
        'summary': summary,
        'daily': daily,
        'response_times': response_times,
        'messages_by_platform': messages_by_platform,
        'hourly_distribution': hourly_distribution
    })

@app.route('/api/metrics/track', methods=['POST'])
def api_track_metric():
    """Track a custom metric."""
    data = request.json
    track_metric(
        data.get('type', 'custom'),
        data.get('name', 'unknown'),
        data.get('value', 1),
        data.get('metadata')
    )
    return jsonify({'status': 'tracked'})

# =============================================================================
# WebSocket Events
# =============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    emit('connected', {'status': 'Connected to Dashboard'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    pass

@socketio.on('send_message')
def handle_send_message(data):
    """Handle sending message from dashboard."""
    platform = data.get('platform', 'telegram')
    chat_id = data.get('chat_id')
    message = data.get('message')
    
    if platform == 'telegram':
        bot_token = get_config('telegram_bot_token')
        if bot_token and chat_id:
            try:
                requests.post(
                    f'https://api.telegram.org/bot{bot_token}/sendMessage',
                    json={'chat_id': chat_id, 'text': message}
                )
                emit('message_sent', {'status': 'success', 'platform': platform})
            except Exception as e:
                emit('message_error', {'error': str(e)})
    
    elif platform == 'copilot':
        # Send to Copilot via GitHub Issue
        github_pat = get_config('github_pat')
        github_repo = get_config('github_repo')
        if github_pat and github_repo:
            # Create issue logic here
            emit('message_sent', {'status': 'success', 'platform': platform})

# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port, debug=os.environ.get('DEBUG', 'false').lower() == 'true')
