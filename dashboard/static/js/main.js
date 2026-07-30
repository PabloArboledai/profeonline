/**
 * Dashboard Main JavaScript
 * =========================
 * Handles WebSocket connections, API calls, and UI interactions
 */

// WebSocket connection
let socket = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeSocket();
    loadStats();
    loadRecentActivity();
    loadCurrentRepo();
});

/**
 * Initialize WebSocket connection
 */
function initializeSocket() {
    socket = io();
    
    socket.on('connect', () => {
        console.log('WebSocket connected');
        updateConnectionStatus(true);
    });
    
    socket.on('disconnect', () => {
        console.log('WebSocket disconnected');
        updateConnectionStatus(false);
    });
    
    socket.on('connected', (data) => {
        console.log('Server:', data.status);
    });
    
    socket.on('new_message', (msg) => {
        addActivityItem('message', `Nuevo mensaje de ${msg.username || 'usuario'}`, msg.content);
        loadStats();
    });
    
    socket.on('copilot_request_created', (data) => {
        showToast(`Issue #${data.issue_number} creado para Copilot`, 'success');
        addActivityItem('copilot', `Solicitud enviada a Copilot`, `Issue #${data.issue_number}`);
        loadStats();
    });
    
    socket.on('copilot_response', (data) => {
        showToast(`Respuesta de Copilot recibida (Issue #${data.issue_number})`, 'success');
        addActivityItem('response', `Copilot respondió`, `Issue #${data.issue_number}`);
        loadStats();
    });
    
    socket.on('telegram_message', (data) => {
        addActivityItem('telegram', `Mensaje de Telegram`, `${data.username}: ${data.text.substring(0, 50)}...`);
    });
    
    socket.on('message_sent', (data) => {
        showToast('Mensaje enviado', 'success');
    });
    
    socket.on('message_error', (data) => {
        showToast(`Error: ${data.error}`, 'error');
    });
}

/**
 * Update connection status indicator
 */
function updateConnectionStatus(connected) {
    const statusEl = document.getElementById('connection-status');
    if (statusEl) {
        const dot = statusEl.querySelector('.dot');
        const text = statusEl.querySelector('span:last-child');
        
        if (connected) {
            dot.classList.remove('disconnected');
            dot.classList.add('connected');
            text.textContent = 'Conectado';
        } else {
            dot.classList.remove('connected');
            dot.classList.add('disconnected');
            text.textContent = 'Desconectado';
        }
    }
}

/**
 * Load dashboard statistics
 */
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        document.getElementById('total-messages').textContent = stats.total_messages || 0;
        document.getElementById('today-messages').textContent = stats.today_messages || 0;
        document.getElementById('pending-requests').textContent = stats.pending_copilot_requests || 0;
        document.getElementById('completed-requests').textContent = stats.completed_copilot_requests || 0;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

/**
 * Load recent activity
 */
async function loadRecentActivity() {
    try {
        const response = await fetch('/api/conversations?per_page=10');
        const conversations = await response.json();
        
        const activityList = document.getElementById('activity-list');
        if (!activityList) return;
        
        if (conversations.length === 0) {
            activityList.innerHTML = '<div class="activity-placeholder"><p>No hay actividad reciente</p></div>';
            return;
        }
        
        activityList.innerHTML = conversations.map(msg => `
            <div class="activity-item">
                <span class="activity-icon">${getActivityIcon(msg.platform)}</span>
                <div class="activity-details">
                    <span class="activity-user">${msg.username || msg.chat_id}</span>
                    <span class="activity-text">${truncateText(msg.content, 50)}</span>
                </div>
                <span class="activity-time">${formatRelativeTime(msg.timestamp)}</span>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading activity:', error);
    }
}

/**
 * Load current repository from config
 */
async function loadCurrentRepo() {
    try {
        const response = await fetch('/api/config');
        const config = await response.json();
        
        const repoEl = document.getElementById('current-repo');
        if (repoEl && config.github_repo) {
            repoEl.textContent = config.github_repo;
        }
    } catch (error) {
        console.error('Error loading config:', error);
    }
}

/**
 * Get icon for activity type
 */
function getActivityIcon(platform) {
    const icons = {
        'telegram': '📱',
        'copilot': '🤖',
        'dashboard': '🖥️',
        'github': '🐙'
    };
    return icons[platform] || '💬';
}

/**
 * Add activity item to the list
 */
function addActivityItem(type, title, content) {
    const activityList = document.getElementById('activity-list');
    if (!activityList) return;
    
    // Remove placeholder if exists
    const placeholder = activityList.querySelector('.activity-placeholder');
    if (placeholder) placeholder.remove();
    
    const icon = getActivityIcon(type);
    const item = document.createElement('div');
    item.className = 'activity-item';
    item.innerHTML = `
        <span class="activity-icon">${icon}</span>
        <div class="activity-details">
            <span class="activity-user">${title}</span>
            <span class="activity-text">${truncateText(content, 50)}</span>
        </div>
        <span class="activity-time">Ahora</span>
    `;
    
    activityList.insertBefore(item, activityList.firstChild);
    
    // Keep only last 10 items
    while (activityList.children.length > 10) {
        activityList.removeChild(activityList.lastChild);
    }
}

/**
 * Truncate text to specified length
 */
function truncateText(text, maxLength) {
    if (!text) return '';
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
}

/**
 * Format timestamp as relative time
 */
function formatRelativeTime(timestamp) {
    const now = new Date();
    const date = new Date(timestamp);
    const diff = Math.floor((now - date) / 1000);
    
    if (diff < 60) return 'Ahora';
    if (diff < 3600) return `${Math.floor(diff / 60)} min`;
    if (diff < 86400) return `${Math.floor(diff / 3600)} h`;
    return `${Math.floor(diff / 86400)} d`;
}

// =============================================================================
// Modal Functions
// =============================================================================

/**
 * Open Copilot modal
 */
function openCopilotModal() {
    document.getElementById('copilot-modal').classList.add('show');
    document.getElementById('copilot-message').focus();
}

/**
 * Close Copilot modal
 */
function closeCopilotModal() {
    document.getElementById('copilot-modal').classList.remove('show');
    document.getElementById('copilot-message').value = '';
}

/**
 * Open Telegram modal
 */
function openTelegramModal() {
    document.getElementById('telegram-modal').classList.add('show');
    document.getElementById('telegram-chat-id').focus();
}

/**
 * Close Telegram modal
 */
function closeTelegramModal() {
    document.getElementById('telegram-modal').classList.remove('show');
    document.getElementById('telegram-chat-id').value = '';
    document.getElementById('telegram-message').value = '';
}

/**
 * Send message to Copilot
 */
async function sendToCopilot() {
    const message = document.getElementById('copilot-message').value.trim();
    
    if (!message) {
        showToast('Escribe un mensaje para enviar a Copilot', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/copilot/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content: message,
                chat_id: 'dashboard'
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showToast(`Issue #${result.issue_number} creado`, 'success');
            closeCopilotModal();
            loadStats();
        } else {
            showToast(`Error: ${result.error}`, 'error');
        }
    } catch (error) {
        showToast('Error al enviar a Copilot', 'error');
        console.error(error);
    }
}

/**
 * Send message to Telegram
 */
async function sendToTelegram() {
    const chatId = document.getElementById('telegram-chat-id').value.trim();
    const message = document.getElementById('telegram-message').value.trim();
    
    if (!chatId || !message) {
        showToast('Completa todos los campos', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/telegram/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chat_id: chatId,
                message: message
            })
        });
        
        if (response.ok) {
            showToast('Mensaje enviado a Telegram', 'success');
            closeTelegramModal();
        } else {
            const error = await response.json();
            showToast(`Error: ${error.error}`, 'error');
        }
    } catch (error) {
        showToast('Error al enviar mensaje', 'error');
        console.error(error);
    }
}

// =============================================================================
// Toast Notifications
// =============================================================================

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    container.appendChild(toast);
    
    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.remove();
    }, 4000);
}

// =============================================================================
// Keyboard Shortcuts
// =============================================================================

document.addEventListener('keydown', (e) => {
    // Escape to close modals
    if (e.key === 'Escape') {
        closeCopilotModal();
        closeTelegramModal();
    }
    
    // Ctrl+K to open Copilot modal
    if (e.ctrlKey && e.key === 'k') {
        e.preventDefault();
        openCopilotModal();
    }
});

// Close modals when clicking outside
document.querySelectorAll('.modal').forEach(modal => {
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('show');
        }
    });
});
