"""
Dashboard Application for Telegram-Copilot Bot Management
==========================================================
A web-based control panel to manage Telegram bots, configure hosting platforms,
view conversation history, and interact with GitHub Copilot agents.
"""

import os
import json
import sqlite3
import threading
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_socketio import SocketIO, emit
import requests

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('DASHBOARD_SECRET_KEY', 'dev-secret-key-change-in-production')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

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
# Routes - Main Pages
# =============================================================================

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')

@app.route('/settings')
def settings():
    """Settings and configuration page."""
    return render_template('settings.html')

@app.route('/conversations')
def conversations():
    """Conversation history page."""
    return render_template('conversations.html')

@app.route('/deploy')
def deploy():
    """Deployment configuration page."""
    return render_template('deploy.html')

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
