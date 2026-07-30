#!/usr/bin/env python3
"""
Notification script for sending Telegram messages when Copilot responds.
Can be triggered by GitHub Actions or run manually.
"""
import os
import sys
import json
import argparse
from datetime import datetime
from typing import Optional

import requests

def send_telegram_message(
    bot_token: str,
    chat_id: int,
    message: str,
    parse_mode: str = "Markdown"
) -> bool:
    """
    Send a message to Telegram.
    
    Args:
        bot_token: Telegram bot token
        chat_id: Target chat ID
        message: Message text
        parse_mode: Message format (Markdown, HTML)
        
    Returns:
        True if successful, False otherwise
    """
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": parse_mode
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        print(f"✅ Message sent to chat {chat_id}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send message: {e}")
        return False


def load_pending_requests(file_path: str) -> dict:
    """Load pending requests from JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️ File not found: {file_path}")
        return {}
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in {file_path}: {e}")
        return {}


def update_request_status(
    file_path: str,
    issue_number: int,
    status: str,
    response: Optional[str] = None
) -> bool:
    """Update the status of a pending request."""
    pending = load_pending_requests(file_path)
    
    key = str(issue_number)
    if key not in pending:
        print(f"⚠️ Issue #{issue_number} not found in pending requests")
        return False
    
    pending[key]['status'] = status
    if response:
        pending[key]['response'] = response
        pending[key]['responded_at'] = datetime.utcnow().isoformat()
    
    try:
        with open(file_path, 'w') as f:
            json.dump(pending, f, indent=2)
        print(f"✅ Updated status for issue #{issue_number}")
        return True
    except Exception as e:
        print(f"❌ Failed to update status: {e}")
        return False


def notify_copilot_response(
    bot_token: str,
    issue_number: int,
    response_text: str,
    responder: str,
    issue_url: str,
    pending_file: str = "telegram-bot/pending_copilot_requests.json"
) -> bool:
    """
    Notify user via Telegram when Copilot responds.
    
    Args:
        bot_token: Telegram bot token
        issue_number: GitHub issue number
        response_text: Copilot's response
        responder: Who responded
        issue_url: URL to the GitHub issue
        pending_file: Path to pending requests file
        
    Returns:
        True if notification sent successfully
    """
    # Load pending requests to find chat ID
    pending = load_pending_requests(pending_file)
    
    key = str(issue_number)
    if key not in pending:
        print(f"⚠️ Issue #{issue_number} not found in pending requests")
        return False
    
    request = pending[key]
    chat_id = request.get('telegram_chat_id')
    
    if not chat_id:
        print(f"❌ No chat_id found for issue #{issue_number}")
        return False
    
    # Truncate long responses
    if len(response_text) > 1500:
        response_text = response_text[:1500] + "\n\n_(Respuesta truncada, ver completa en GitHub)_"
    
    # Format message
    message = (
        f"🤖 **¡Copilot ha respondido!**\n\n"
        f"📋 Issue #{issue_number}\n"
        f"👤 Respondió: {responder}\n\n"
        f"**Respuesta:**\n{response_text}\n\n"
        f"🔗 [Ver en GitHub]({issue_url})"
    )
    
    # Send notification
    success = send_telegram_message(bot_token, chat_id, message)
    
    if success:
        # Update request status
        update_request_status(pending_file, issue_number, "responded", response_text)
    
    return success


def main():
    parser = argparse.ArgumentParser(
        description="Send Telegram notifications for Copilot responses"
    )
    parser.add_argument(
        "--issue",
        type=int,
        required=True,
        help="GitHub issue number"
    )
    parser.add_argument(
        "--response",
        type=str,
        required=True,
        help="Copilot's response text"
    )
    parser.add_argument(
        "--responder",
        type=str,
        default="copilot[bot]",
        help="Username of who responded"
    )
    parser.add_argument(
        "--url",
        type=str,
        required=True,
        help="URL to the GitHub issue"
    )
    parser.add_argument(
        "--pending-file",
        type=str,
        default="telegram-bot/pending_copilot_requests.json",
        help="Path to pending requests file"
    )
    
    args = parser.parse_args()
    
    # Get bot token from environment
    bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        print("❌ TELEGRAM_BOT_TOKEN environment variable not set")
        sys.exit(1)
    
    # Send notification
    success = notify_copilot_response(
        bot_token=bot_token,
        issue_number=args.issue,
        response_text=args.response,
        responder=args.responder,
        issue_url=args.url,
        pending_file=args.pending_file
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
