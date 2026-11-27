#!/usr/bin/env python3
"""
Multi-Bot Gateway for Speckit/Agora Role-Based Bots
Routes events/commands to appropriate role-based bot.

This module provides the universal integration that ALL projects use.
"""

import os
import json
import yaml
import requests
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class BotConfig:
    name: str
    token: str
    username: str
    role: str
    purpose: str
    permissions: List[str]
    chat_ids: List[str]
    commands: List[str]

class RoleBot:
    def __init__(self, config: BotConfig):
        self.config = config
        self.base_url = f"https://api.telegram.org/bot{config.token}"
        self.allowed_users = set(config.chat_ids) if config.chat_ids else None
    
    def check_permission(self, user_id: str) -> bool:
        if self.allowed_users is None:
            return True
        return str(user_id) in self.allowed_users
    
    def send_message(self, chat_id: str, text: str, parse_mode: str = "Markdown") -> bool:
        url = f"{self.base_url}/sendMessage"
        payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
        try:
            resp = requests.post(url, json=payload, timeout=10)
            return resp.status_code == 200
        except Exception as e:
            print(f"[{self.config.role}] Send failed: {e}")
            return False
    
    def broadcast(self, text: str, parse_mode: str = "Markdown") -> Dict[str, bool]:
        """모든 구성된 chat_ids로 전송"""
        results = {}
        for chat_id in self.config.chat_ids:
            results[chat_id] = self.send_message(chat_id, text, parse_mode)
        return results
    
    def execute_command(self, command: str, args: List[str], user_id: str) -> str:
        if not self.check_permission(user_id):
            return f"❌ 권한 없음: {self.config.role} 봇은 허용된 사용자만 사용 가능"
        
        cmd_map = {
            "researcher": self._cmd_researcher,
            "architect": self._cmd_architect,
            "coder": self._cmd_coder,
            "reviewer": self._cmd_reviewer,
            "tester": self._cmd_tester,
        }
        handler = cmd_map.get(self.config.role)
        if handler:
            return handler(command, args)
        return f"알 수 없는 명령: {command}"
    
    def _cmd_researcher(self, cmd: str, args: List[str]) -> str:
        return f"🔬 Researcher: `{cmd} {' '.join(args)}` 실행 예정"
    
    def _cmd_architect(self, cmd: str, args: List[str]) -> str:
        return f"🏗️ Architect: `{cmd} {' '.join(args)}` 실행 예정"
    
    def _cmd_coder(self, cmd: str, args: List[str]) -> str:
        return f"💻 Coder: `{cmd} {' '.join(args)}` 실행 예정"
    
    def _cmd_reviewer(self, cmd: str, args: List[str]) -> str:
        return f"👁️ Reviewer: `{cmd} {' '.join(args)}` 실행 예정"
    
    def _cmd_tester(self, cmd: str, args: List[str]) -> str:
        return f"🧪 Tester: `{cmd} {' '.join(args)}` 실행 예정"


class MultiBotGateway:
    def __init__(self, config_path: str = "/Users/amaster/.hermes/telegram_bots.yaml"):
        self.bots: Dict[str, RoleBot] = {}
        self.load_config(config_path)
    
    def load_config(self, config_path: str):
        with open(config_path) as f:
            config = yaml.safe_load(f)
        
        for role, bot_config in config["bots"].items():
            # 환경변수 치환
            token = bot_config["token"]
            if token.startswith("${") and token.endswith("}"):
                env_var = token[2:-1]
                token = os.environ.get(env_var, "")
            
            chat_ids = bot_config.get("chat_ids", [])
            processed_chat_ids = []
            for cid in chat_ids:
                if cid.startswith("${") and cid.endswith("}"):
                    env_var = cid[2:-1]
                    cid = os.environ.get(env_var, "")
                processed_chat_ids.append(cid)
            
            bc = BotConfig(
                name=role,
                token=token,
                username=bot_config["username"],
                role=bot_config["role"],
                purpose=bot_config["purpose"],
                permissions=bot_config["permissions"],
                chat_ids=processed_chat_ids,
                commands=bot_config.get("commands", []),
            )
            self.bots[role] = RoleBot(bc)
            print(f"✅ Loaded bot: {role} (@{bot_config['username']})")
    
    def route_event(self, event_type: str, payload: Dict) -> Dict[str, bool]:
        """이벤트 타입에 따라 적절한 역할 봇으로 라우팅"""
        routing = {
            "approval_request": "reviewer",
            "budget_alert": "architect",
            "phase_transition": "architect",
            "research_needed": "researcher",
            "code_review": "reviewer",
            "implementation": "coder",
            "test_request": "tester",
            "security_audit": "reviewer",
            "deployment": "architect",
        }
        
        role = routing.get(event_type)
        if role and role in self.bots:
            bot = self.bots[role]
            message = self._format_event_message(event_type, payload)
            return bot.broadcast(message)
        return {}
    
    def handle_command(self, role: str, user_id: str, command: str, args: List[str]) -> str:
        if role in self.bots:
            return self.bots[role].execute_command(command, args, user_id)
        return f"❌ 알 수 없는 역할: {role}"
    
    def _format_event_message(self, event_type: str, payload: Dict) -> str:
        formats = {
            "approval_request": f"⏳ *승인 요청*\n{payload.get('title', '')}\n금액: {payload.get('amount', 0):,} KRW",
            "budget_alert": f"💰 *예산 알림*\n사용률: {payload.get('pct', 0)}%\n잔여: {payload.get('remaining', 0):,} KRW",
            "phase_transition": f"🚀 *Phase 전환*\nPhase {payload.get('phase')}: {payload.get('name')}\n상태: {payload.get('status')}",
            "test_request": f"🧪 *테스트 요청*\nPhase: {payload.get('phase', 'N/A')}\n테스트: {', '.join(payload.get('tests', []))}",
            "implementation": f"💻 *구현 요청*\nTask: {payload.get('task', 'N/A')}\nSpec: {payload.get('spec', 'N/A')[:100]}",
            "code_review": f"👁️ *코드 리뷰 요청*\nPR: {payload.get('pr', 'N/A')}\nFiles: {', '.join(payload.get('files', []))}",
            "research_needed": f"🔬 *연구 요청*\nTopic: {payload.get('topic', 'N/A')}",
            "security_audit": f"🔒 *보안 감사*\nTarget: {payload.get('target', 'N/A')}",
            "deployment": f"🚀 *배포 요청*\nEnv: {payload.get('env', 'N/A')}\nVersion: {payload.get('version', 'N/A')}",
        }
        return formats.get(event_type, f"📋 {event_type}: {payload}")


if __name__ == "__main__":
    import sys
    
    gateway = MultiBotGateway()
    
    if len(sys.argv) < 3:
        print("Usage: python multi_bot_gateway.py <event|command> <role> [args...]")
        print("Events: approval_request, budget_alert, phase_transition, research_needed, code_review, implementation, test_request")
        sys.exit(1)
    
    action = sys.argv[1]
    if action == "event":
        event_type = sys.argv[2]
        import json
        payload = json.loads(sys.stdin.read()) if not sys.stdin.isatty() else {}
        results = gateway.route_event(event_type, payload)
        print(f"Broadcast results: {results}")
    elif action == "command":
        role = sys.argv[2]
        command = sys.argv[3]
        args = sys.argv[4:]
        user_id = os.environ.get("TELEGRAM_USER_ID", "unknown")
        result = gateway.handle_command(role, user_id, command, args)
        print(result)