#!/usr/bin/env python3
"""
Installation Verification Script
Universal AI Engineering Platform 설치 검증
"""

import argparse
import subprocess
import sys
import json
import requests
from pathlib import Path

def run_cmd(cmd, cwd=None):
    """명령 실행"""
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def check_paperclip(base_url="http://localhost:3001/api"):
    """Paperclip 헬스체크"""
    print("🔍 Checking Paperclip...")
    try:
        resp = requests.get(f"{base_url}/liveness", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("status") == "ok":
                print(f"  ✅ Paperclip healthy (commit: {data.get('commit', 'unknown')[:8]})")
                return True
        print(f"  ❌ Paperclip unhealthy: {resp.status_code}")
        return False
    except Exception as e:
        print(f"  ❌ Paperclip connection failed: {e}")
        return False

def check_companies(base_url="http://localhost:3001/api", project_name=None):
    """조직 확인"""
    print("🏢 Checking companies...")
    try:
        resp = requests.get(f"{base_url}/companies", timeout=5)
        if resp.status_code == 200:
            companies = resp.json()
            print(f"  ✅ Found {len(companies)} companies")
            for c in companies:
                print(f"    - {c['name']} ({c['id'][:8]}...) - Budget: {c.get('budgetMonthlyCents', 0)/100:,.0f} KRW")
                if project_name and c['name'] == project_name:
                    print(f"    ✅ Project company found: {c['name']}")
            return True
        print(f"  ❌ Failed to get companies: {resp.status_code}")
        return False
    except Exception as e:
        print(f"  ❌ Companies check failed: {e}")
        return False

def check_telegram_bots():
    """Telegram 봇 테스트"""
    print("🤖 Testing Telegram bots...")
    try:
        from multi_bot_gateway import MultiBotGateway
        gateway = MultiBotGateway()
        results = gateway.route_event('test_request', {'phase': '1', 'tests': ['verify']})
        if results.get('382773750') or any(results.values()):
            print("  ✅ Telegram bots responding")
            return True
        else:
            print("  ❌ Telegram bots not responding")
            return False
    except Exception as e:
        print(f"  ❌ Telegram bot test failed: {e}")
        return False

def check_project_structure(project_path):
    """프로젝트 구조 확인"""
    print(f"📁 Checking project structure: {project_path}")
    path = Path(project_path)
    
    required = [
        ".hermes/config.yaml",
        ".hermes/telegram_bots.yaml",
        ".hermes/governance/config.json",
        ".hermes/governance/multi_bot_gateway.py",
        ".hermes/governance/telegram_paperclip_gateway.py",
        ".hermes/governance/phase_control.py",
        ".hermes/governance/paperclip_client.py",
        ".hermes/governance/platform_integrator.py",
        ".speckit/llm_providers.yaml",
        ".speckit/routing_rules.yaml",
        ".specs/tasks.md",
        "SOUL.md",
        ".agora/team.json",
    ]
    
    all_ok = True
    for f in required:
        fp = path / f
        if fp.exists():
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f} (missing)")
            all_ok = False
    
    # Agora workers
    workers = ["leader", "architect", "developer", "reviewer", "tester", "devops", "researcher", "writer"]
    for w in workers:
        fp = path / ".agora" / "workers" / f"{w}.json"
        if fp.exists():
            print(f"  ✅ .agora/workers/{w}.json")
        else:
            print(f"  ❌ .agora/workers/{w}.json (missing)")
            all_ok = False
    
    # Speckit profiles
    profiles = ["coder", "architect", "researcher", "reviewer", "tester", "orchestrator", "planner", "docwriter", "memorykeeper"]
    for p in profiles:
        fp = path / ".hermes" / "speckit" / "profiles" / p / "llm_providers.yaml"
        if fp.exists():
            print(f"  ✅ .hermes/speckit/profiles/{p}/llm_providers.yaml")
        else:
            print(f"  ❌ .hermes/speckit/profiles/{p}/llm_providers.yaml (missing)")
            all_ok = False
    
    return all_ok

def check_crons():
    """크론 등록 확인"""
    print("⏰ Checking crons...")
    try:
        result = subprocess.run("crontab -l", shell=True, capture_output=True, text=True)
        lines = result.stdout.strip().split('\n')
        self_learning = [l for l in lines if 'self-learning' in l or 'background-reviewer' in l or 'vector-knowledge' in l or 'experience-replay' in l or 'prompt-optimizer' in l or 'learning-loop' in l or 'skill-workshop' in l]
        count = len(self_learning)
        if count >= 6:
            print(f"  ✅ {count} self-learning crons registered")
            for l in self_learning:
                print(f"    {l.strip()}")
            return True
        else:
            print(f"  ❌ Only {count}/6 self-learning crons found")
            return False
    except Exception as e:
        print(f"  ❌ Crontab check failed: {e}")
        return False

def check_daemons():
    """데몬 프로세스 확인"""
    print("🔄 Checking daemons...")
    result = subprocess.run("ps aux | grep -E '(paperclip_gateway|multi_bot)' | grep -v grep", shell=True, capture_output=True, text=True)
    if result.stdout.strip():
        print("  ✅ Daemons running:")
        for line in result.stdout.strip().split('\n'):
            print(f"    {line.strip()}")
        return True
    else:
        print("  ❌ No daemons running")
        return False

def main():
    parser = argparse.ArgumentParser(description="Verify Universal AI Platform installation")
    parser.add_argument("--project", required=True, help="Project name")
    parser.add_argument("--path", required=True, help="Project path")
    parser.add_argument("--paperclip-url", default="http://localhost:3001/api", help="Paperclip API URL")
    args = parser.parse_args()
    
    print(f"\n🔍 Verifying Universal AI Platform: {args.project}")
    print(f"   Path: {args.path}")
    print(f"   Paperclip: {args.paperclip_url}")
    print()
    
    checks = [
        ("Paperclip Health", lambda: check_paperclip(args.paperclip_url)),
        ("Companies", lambda: check_companies(args.paperclip_url, args.project)),
        ("Telegram Bots", check_telegram_bots),
        ("Project Structure", lambda: check_project_structure(args.path)),
        ("Crons", check_crons),
        ("Daemons", check_daemons),
    ]
    
    results = []
    for name, check_fn in checks:
        try:
            result = check_fn()
            results.append((name, result))
        except Exception as e:
            print(f"  ❌ {name} check failed with exception: {e}")
            results.append((name, False))
    
    print("\n" + "="*50)
    print("📊 VERIFICATION SUMMARY")
    print("="*50)
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False
    
    print("="*50)
    if all_passed:
        print("\n🎉 All checks passed! Platform is ready.")
        sys.exit(0)
    else:
        print("\n❌ Some checks failed. Please review the output above.")
        sys.exit(1)

if __name__ == "__main__":
    main()