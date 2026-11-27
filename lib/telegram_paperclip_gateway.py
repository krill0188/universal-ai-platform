#!/usr/bin/env python3
"""
Telegram Gateway ↔ Paperclip Integration
Sends Paperclip events (approvals, budget alerts, phase transitions) to Telegram.
"""

import os
import json
import asyncio
import requests
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

# Telegram Bot API
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Paperclip API
PAPERCLIP_API_URL = os.environ.get("PAPERCLIP_API_URL", "http://localhost:3001/api")

class TelegramPaperclipGateway:
    """Bridge between Paperclip governance events and Telegram notifications."""
    
    def __init__(self, bot_token: str = None, chat_id: str = None, paperclip_url: str = None):
        self.bot_token = bot_token or TELEGRAM_BOT_TOKEN
        self.chat_id = chat_id or TELEGRAM_CHAT_ID
        self.paperclip_url = paperclip_url or PAPERCLIP_API_URL
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}" if self.bot_token else None
        
        # State file for tracking sent notifications
        self.state_file = Path("/Users/amaster/.hermes/state/telegram_gateway_state.json")
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.sent_notifications = self._load_state()
    
    def _load_state(self) -> Dict:
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text())
            except:
                return {}
        return {"processed_approvals": [], "processed_budgets": []}
    
    def _save_state(self):
        self.state_file.write_text(json.dumps(self.sent_notifications, indent=2))
    
    def send_message(self, text: str, parse_mode: str = "Markdown") -> bool:
        """Send a message to Telegram."""
        if not self.bot_token or not self.chat_id:
            print("Telegram not configured (missing bot token or chat ID)")
            return False
        
        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to send Telegram message: {e}")
            return False
    
    def format_approval_message(self, approval: Dict) -> str:
        """Format approval notification for Telegram."""
        status_emoji = {"pending": "⏳", "approved": "✅", "rejected": "❌"}
        emoji = status_emoji.get(approval.get("status", ""), "📋")
        
        amount = approval.get("payload", {}).get("amountCents", 0) / 100
        currency = approval.get("payload", {}).get("currency", "KRW")
        
        return (
            f"{emoji} *Paperclip Approval Update*\n\n"
            f"*ID:* `{approval.get('id', 'N/A')[:8]}...`\n"
            f"*Status:* {approval.get('status', 'unknown').upper()}\n"
            f"*Type:* {approval.get('type', 'N/A')}\n"
            f"*Amount:* {amount:,.0f} {currency}\n"
            f"*Requested:* {approval.get('requested_at', 'N/A')}\n"
            f"*Decided:* {approval.get('decided_at', 'N/A') or 'Pending'}\n"
            f"*Reason:* {approval.get('decision_reason', 'N/A')}"
        )
    
    def format_budget_alert(self, company_id: str, budget: Dict) -> str:
        """Format budget alert for Telegram."""
        monthly = budget.get("monthly_cents", 0) / 100
        spent = budget.get("spent_cents", 0) / 100
        remaining = budget.get("remaining_cents", 0) / 100
        pct = (spent / monthly * 100) if monthly > 0 else 0
        
        alert_emoji = "🔴" if pct > 90 else "🟡" if pct > 70 else "🟢"
        
        return (
            f"{alert_emoji} *Paperclip Budget Alert*\n\n"
            f"*Company:* `{company_id[:8]}...`\n"
            f"*Monthly Budget:* {monthly:,.0f} KRW\n"
            f"*Spent:* {spent:,.0f} KRW ({pct:.1f}%)\n"
            f"*Remaining:* {remaining:,.0f} KRW"
        )
    
    def format_phase_transition(self, project: str, phase: int, phase_name: str, status: str) -> str:
        """Format phase transition notification."""
        status_emoji = {"completed": "✅", "started": "🚀", "pending": "⏳"}
        emoji = status_emoji.get(status, "📋")
        
        return (
            f"{emoji} *Phase Transition: {project}*\n\n"
            f"*Phase:* {phase} ({phase_name})\n"
            f"*Status:* {status.upper()}\n"
            f"*Time:* {datetime.utcnow().isoformat()}Z"
        )
    
    def check_and_notify_approvals(self, company_id: str) -> int:
        """Check Paperclip for new approvals and send notifications."""
        try:
            url = f"{self.paperclip_url}/companies/{company_id}/approvals"
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return 0
            
            approvals = response.json()
            sent = 0
            
            for approval in approvals:
                approval_id = approval.get("id")
                if approval_id and approval_id not in self.sent_notifications.get("processed_approvals", []):
                    # Send notification
                    message = self.format_approval_message(approval)
                    if self.send_message(message):
                        self.sent_notifications.setdefault("processed_approvals", []).append(approval_id)
                        sent += 1
            
            if sent > 0:
                self._save_state()
            
            return sent
        except Exception as e:
            print(f"Error checking approvals: {e}")
            return 0
    
    def check_and_notify_budget(self, company_id: str) -> int:
        """Check budget status and send alerts if needed."""
        try:
            url = f"{self.paperclip_url}/companies/{company_id}/costs/summary"
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return 0
            
            budget = response.json()
            monthly = budget.get("monthly_cents", 0)
            spent = budget.get("spent_cents", 0)
            
            if monthly > 0:
                pct = (spent / monthly) * 100
                # Alert at 70%, 90%, 100%
                for threshold in [70, 90, 100]:
                    key = f"budget_{company_id}_{threshold}"
                    if pct >= threshold and key not in self.sent_notifications.get("processed_budgets", []):
                        message = self.format_budget_alert(company_id, budget)
                        if self.send_message(message):
                            self.sent_notifications.setdefault("processed_budgets", []).append(key)
                            self._save_state()
                            return 1
            return 0
        except Exception as e:
            print(f"Error checking budget: {e}")
            return 0
    
    def notify_phase_transition(self, project: str, phase: int, phase_name: str, status: str) -> bool:
        """Send phase transition notification."""
        message = self.format_phase_transition(project, phase, phase_name, status)
        return self.send_message(message)
    
    def run_monitoring_cycle(self, company_id: str, project_name: str, phases: Dict) -> Dict:
        """Run one monitoring cycle."""
        results = {
            "approvals_notified": 0,
            "budget_alerts": 0,
            "phase_notifications": 0
        }
        
        # Check approvals
        results["approvals_notified"] = self.check_and_notify_approvals(company_id)
        
        # Check budget
        results["budget_alerts"] = self.check_and_notify_budget(company_id)
        
        return results


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Telegram-Paperclip Gateway")
    parser.add_argument("--bot-token", help="Telegram bot token")
    parser.add_argument("--chat-id", help="Telegram chat ID")
    parser.add_argument("--company-id", help="Paperclip company ID")
    parser.add_argument("--project", help="Project name")
    parser.add_argument("--paperclip-url", default="http://localhost:3001/api", help="Paperclip API URL")
    parser.add_argument("--mode", choices=["once", "daemon"], default="once", help="Run mode")
    parser.add_argument("--interval", type=int, default=60, help="Daemon interval (seconds)")
    args = parser.parse_args()
    
    if not args.bot_token:
        args.bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not args.chat_id:
        args.chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    
    if not args.bot_token or not args.chat_id:
        print("Error: Telegram bot token and chat ID required (--bot-token/--chat-id or TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID env vars)")
        return 1
    
    if not args.company_id:
        print("Error: --company-id required")
        return 1
    
    gateway = TelegramPaperclipGateway(
        bot_token=args.bot_token,
        chat_id=args.chat_id,
        paperclip_url=args.paperclip_url
    )
    
    if args.mode == "once":
        results = gateway.run_monitoring_cycle(args.company_id, args.project or "Project", {})
        print(f"Cycle complete: {results}")
    else:
        print(f"Starting daemon mode (interval: {args.interval}s)...")
        while True:
            try:
                results = gateway.run_monitoring_cycle(args.company_id, args.project or "Project", {})
                print(f"Cycle: {results}")
            except KeyboardInterrupt:
                print("Stopped")
                break
            except Exception as e:
                print(f"Error: {e}")
            import time
            time.sleep(args.interval)
    
    return 0


if __name__ == "__main__":
    exit(main())