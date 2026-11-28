#!/usr/bin/env python3
"""
Universal AI Platform - Main CLI Entry Point
Provides: universal-bootstrap, universal-daemon, universal-onboard, universal-status, universal-verify
"""

import os
import sys
import argparse
import subprocess
import json
import yaml
from pathlib import Path

PLATFORM_ROOT = Path(__file__).parent.parent
TEMPLATES_DIR = PLATFORM_ROOT / "templates"
LIB_DIR = PLATFORM_ROOT / "lib"
SKILLS_DIR = PLATFORM_ROOT / "skills"

def run_cmd(cmd, cwd=None, env=None):
    """Run command and return result"""
    env = env or os.environ.copy()
    result = subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True)
    return result

def cmd_bootstrap(args):
    """Bootstrap a new project with Universal AI Platform"""
    project_name = args.project
    project_path = Path(args.path).expanduser().resolve()
    project_desc = args.desc or f"Universal AI Project: {project_name}"
    budget_krw = args.budget * 100  # Convert to cents
    
    print(f"\n🚀 Bootstrapping: {project_name}")
    print(f"   Path: {project_path}")
    print(f"   Budget: {args.budget:,} KRW/month")
    
    # Create project structure
    dirs = [
        ".specs", ".speckit", ".agora", ".agora/workers",
        ".hermes/governance", ".hermes/speckit/profiles",
        ".hermes/speckit/profiles/coder",
        ".hermes/speckit/profiles/architect",
        ".hermes/speckit/profiles/researcher",
        ".hermes/speckit/profiles/reviewer",
        ".hermes/speckit/profiles/tester",
        ".hermes/speckit/profiles/orchestrator",
        ".hermes/speckit/profiles/planner",
        ".hermes/speckit/profiles/docwriter",
        ".hermes/speckit/profiles/memorykeeper",
    ]
    for d in dirs:
        (project_path / d).mkdir(parents=True, exist_ok=True)
    
    # Context for templates
    import re
    prefix = re.sub(r'[^A-Za-z]', '', project_name).upper()[:5]
    if len(prefix) < 2:
        prefix = "PRJ"
    
    ctx = {
        "project_name": project_name,
        "project_path": str(project_path),
        "project_desc": project_desc,
        "project_budget_krw": args.budget * 100,
        "project_budget_cents": args.budget * 100,
        "issue_prefix": prefix,
        "paperclip_url": "http://localhost:7979/api",
        "paperclip_port": 7979,
        "hermes_port": 2455,
        "frontend_port": 3000,
        "chat_id": os.environ.get("TELEGRAM_CHAT_ID", "YOUR_CHAT_ID"),
        "alert_bot_token": os.environ.get("TELEGRAM_ALERT_BOT_TOKEN", ""),
        "researcher_bot_token": os.environ.get("TELEGRAM_RESEARCHER_BOT_TOKEN", ""),
        "architect_bot_token": os.environ.get("TELEGRAM_ARCHITECT_BOT_TOKEN", ""),
        "coder_bot_token": os.environ.get("TELEGRAM_CODER_BOT_TOKEN", ""),
        "reviewer_bot_token": os.environ.get("TELEGRAM_REVIEWER_BOT_TOKEN", ""),
        "tester_bot_token": os.environ.get("TELEGRAM_TESTER_BOT_TOKEN", ""),
        "nim_key_1": os.environ.get("NVIDIA_API_KEY", ""),
        "nim_key_2": os.environ.get("HERMES_NIM_KEY_2", ""),
        "nim_key_3": os.environ.get("HERMES_NIM_KEY_3", ""),
        "or_key_1": os.environ.get("OPENROUTER_API_KEY", ""),
        "or_key_2": os.environ.get("HERMES_OR_KEY_2", ""),
        "or_key_3": os.environ.get("HERMES_OR_KEY_3", ""),
        "team_name": f"{project_name}-Team",
        "worker_roles": [
            "leader", "architect", "developer", "reviewer",
            "tester", "devops", "researcher", "writer"
        ],
        "crons": {
            "bg_reviewer": "0 */6 * * *",
            "vector_knowledge": "0 3 * * *",
            "exp_replay": "0 4 * * 0",
            "prompt_opt": "0 2 * * 1",
            "learning_loop": "0 1 * * *",
            "skill_ws": "0 5 * * 0",
        }
    }
    
    # Copy library files
    lib_dest = project_path / ".hermes" / "governance"
    lib_dest.mkdir(parents=True, exist_ok=True)
    for f in ["paperclip_client.py", "platform_integrator.py", 
              "multi_bot_gateway.py", "telegram_paperclip_gateway.py", "phase_control.py"]:
        src = LIB_DIR / f
        if src.exists():
            import shutil
            shutil.copy(src, lib_dest / f)
            print(f"  ✅ {f}")
    
    # Copy skills
    skills_dest = project_path / ".hermes" / "skills"
    if SKILLS_DIR.exists():
        import shutil
        shutil.copytree(SKILLS_DIR, skills_dest, dirs_exist_ok=True)
        print(f"  ✅ skills/ copied")
    
    # Render templates using Jinja2
    try:
        from jinja2 import Environment, FileSystemLoader
        jinja_env = Environment(
            loader=FileSystemLoader(str(TEMPLATES_DIR)),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        
        templates = [
            ("hermes/config.yaml.j2", project_path / ".hermes" / "config.yaml"),
            ("hermes/telegram_bots.yaml.j2", project_path / ".hermes" / "telegram_bots.yaml"),
            ("project/.hermes/governance/telegram_bots.yaml.j2", 
             project_path / ".hermes/governance/telegram_bots.yaml"),
            ("project/.hermes/governance/multi_bot_gateway.py",
             project_path / ".hermes/governance/multi_bot_gateway.py"),
            ("project/.hermes/governance/telegram_paperclip_gateway.py",
             project_path / ".hermes/governance/telegram_paperclip_gateway.py"),
            ("project/.hermes/governance/phase_control.py",
             project_path / ".hermes/governance/phase_control.py"),
            ("project/.hermes/governance/paperclip_client.py",
             project_path / ".hermes/governance/paperclip_client.py"),
            ("project/.hermes/governance/platform_integrator.py",
             project_path / ".hermes/governance/platform_integrator.py"),
            ("project/.hermes/governance/config.json.j2",
             project_path / ".hermes/governance/config.json"),
            ("project/.speckit/llm_providers.yaml.j2",
             project_path / ".speckit/llm_providers.yaml"),
            ("project/.speckit/routing_rules.yaml.j2",
             project_path / ".speckit/routing_rules.yaml"),
        ]
        
        for role in ["coder", "architect", "researcher", "reviewer", "tester",
                     "orchestrator", "planner", "docwriter", "memorykeeper"]:
            templates.append((
                f"project/.hermes/speckit/profiles/{role}/llm_providers.yaml.j2",
                project_path / f".hermes/speckit/profiles/{role}/llm_providers.yaml"
            ))
        
        for role in ["leader", "architect", "developer", "reviewer", "tester",
                     "devops", "researcher", "writer"]:
            templates.append((
                f"project/.agora/workers/{role}.json.j2",
                project_path / f".agora/workers/{role}.json"
            ))
        
        templates.append(("project/.agora/team.json.j2", project_path / ".agora/team.json"))
        templates.append(("project/.specs/tasks.md.j2", project_path / ".specs/tasks.md"))
        templates.append(("project/SOUL.md.j2", project_path / "SOUL.md"))
        
        for tmpl, out in templates:
            try:
                template = jinja_env.get_template(tmpl)
                content = template.render(**ctx)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(content)
                print(f"  ✅ {out.relative_to(project_path)}")
            except Exception as e:
                print(f"  ⚠️ Template {tmpl}: {e}")
    except ImportError:
        print("  ⚠️ Jinja2 not installed, skipping template rendering")
    
    print(f"\n✅ Bootstrap complete for {project_name}!")
    print(f"   Next steps:")
    print(f"   1. cd {project_path}")
    print(f"   2. cp .env.template .env  # Fill in your API keys and tokens")
    print(f"   3. hermes universal-onboard  # Create Paperclip organization")
    print(f"   4. hermes universal-daemon start  # Start gateways")

def cmd_onboard(args):
    """Create Paperclip organization and setup governance"""
    print("🏢 Creating Paperclip organization...")
    result = run_cmd("hermes paperclip onboard -y --run")
    if result.returncode == 0:
        print("  ✅ Paperclip organization created")
    else:
        print(f"  ❌ Failed: {result.stderr}")
        return 1
    
    print("👥 Creating Agora team...")
    # This would read from project config
    result = run_cmd("hermes agora create_team --name $(basename $(pwd))-Team --project $(basename $(pwd))")
    if result.returncode == 0:
        print("  ✅ Agora team created")
    
    print("📐 Initializing Speckit...")
    result = run_cmd("hermes speckit init --project $(basename $(pwd))")
    if result.returncode == 0:
        print("  ✅ Speckit initialized")
    
    print("⚙️ Enabling Phase Control...")
    run_cmd("hermes skill enable phase-control")
    run_cmd("hermes skill enable speckit-workflow")
    print("  ✅ Skills enabled")
    
    print("\n✅ Onboarding complete!")
    return 0

def cmd_daemon(args):
    """Start/stop Paperclip + Telegram gateways"""
    action = args.action
    project_path = Path.cwd()
    
    if action == "start":
        print("🔔 Starting Paperclip Gateway Daemon...")
        # Read company ID from Paperclip
        result = run_cmd("curl -s http://localhost:7979/api/companies | jq -r '.[] | select(.name==\"$(basename $(pwd))\") | .id'")
        company_id = result.stdout.strip()
        
        if not company_id or company_id == "null":
            print("  ❌ Company not found. Run 'hermes universal-onboard' first")
            return 1
        
        # Start Paperclip Gateway
        gateway_cmd = (
            f"cd {project_path} && nohup python3 .hermes/governance/telegram_paperclip_gateway.py "
            f"--bot-token \"$TELEGRAM_ALERT_BOT_TOKEN\" "
            f"--chat-id \"$TELEGRAM_CHAT_ID\" "
            f"--company-id \"{company_id}\" "
            f"--project \"$(basename {project_path})\" "
            f"--mode daemon --interval 60 > ~/paperclip_gateway.log 2>&1 &"
        )
        run_cmd(gateway_cmd)
        print("  ✅ Paperclip Gateway started")
        
        # Start Multi-Bot Gateway
        bot_cmd = (
            f"cd {project_path} && nohup python3 .hermes/governance/multi_bot_gateway.py "
            f"--config .hermes/telegram_bots.yaml "
            f"--mode daemon > ~/multi_bot_gateway.log 2>&1 &"
        )
        run_cmd(bot_cmd)
        print("  ✅ Multi-Bot Gateway started")
        
    elif action == "stop":
        print("🛑 Stopping gateways...")
        run_cmd("pkill -f telegram_paperclip_gateway")
        run_cmd("pkill -f multi_bot_gateway")
        print("  ✅ Gateways stopped")
        
    elif action == "status":
        pg = run_cmd("pgrep -f telegram_paperclip_gateway")
        mg = run_cmd("pgrep -f multi_bot_gateway")
        print(f"Paperclip Gateway: {'Running (PID: ' + pg.stdout.strip() + ')' if pg.stdout.strip() else 'Stopped'}")
        print(f"Multi-Bot Gateway: {'Running (PID: ' + mg.stdout.strip() + ')' if mg.stdout.strip() else 'Stopped'}")
    
    return 0

def cmd_status(args):
    """Show platform status"""
    print("📊 Universal AI Platform Status")
    print("=" * 50)
    
    # Paperclip
    result = run_cmd("curl -s http://localhost:7979/api/liveness")
    if result.returncode == 0 and "alive" in result.stdout:
        print("✅ Paperclip: Running (port 7979)")
        
        # Company info
        result = run_cmd("curl -s http://localhost:7979/api/companies")
        if result.returncode == 0:
            companies = json.loads(result.stdout)
            for c in companies:
                print(f"   Company: {c.get('name')} (ID: {c.get('id')})")
    else:
        print("❌ Paperclip: Not running")
    
    # Hermes
    result = run_cmd("curl -s http://localhost:2455/health")
    if result.returncode == 0:
        print("✅ Hermes: Running (port 2455)")
    else:
        print("❌ Hermes: Not running")
    
    # Phase
    phase_file = Path(".hermes/governance/phase_state.json")
    if phase_file.exists():
        with open(phase_file) as f:
            phase_data = json.load(f)
        print(f"📍 Current Phase: {phase_data.get('current_phase', 'Unknown')}")
        print(f"   Status: {phase_data.get('status', 'Unknown')}")
    
    # Budget
    result = run_cmd("curl -s http://localhost:7979/api/companies/$(curl -s http://localhost:7979/api/companies | jq -r '.[] | select(.name==\"$(basename $(pwd))\") | .id')/costs/summary")
    if result.returncode == 0:
        try:
            budget = json.loads(result.stdout)
            print(f"💰 Budget: {budget.get('used_cents', 0)/100:,.0f} / {budget.get('budget_cents', 0)/100:,.0f} KRW")
        except:
            pass
    
    # Daemons
    pg = run_cmd("pgrep -f telegram_paperclip_gateway")
    mg = run_cmd("pgrep -f multi_bot_gateway")
    print(f"🔔 Paperclip Gateway: {'Running' if pg.stdout.strip() else 'Stopped'}")
    print(f"🤖 Multi-Bot Gateway: {'Running' if mg.stdout.strip() else 'Stopped'}")
    
    return 0

def cmd_verify(args):
    """Run end-to-end verification"""
    print("🔍 Running Universal AI Platform Verification")
    print("=" * 50)
    
    checks = [
        ("Paperclip API", "curl -s http://localhost:7979/api/liveness | grep -q alive"),
        ("Paperclip Companies", "curl -s http://localhost:7979/api/companies | jq -e 'length > 0'"),
        ("Hermes Health", "curl -s http://localhost:2455/health | grep -q ok"),
        ("Phase Control Skill", "hermes skill list | grep -q phase-control"),
        ("Speckit Workflow Skill", "hermes skill list | grep -q speckit-workflow"),
        ("Self-Learning Skills", "hermes skill list | grep -q background-reviewer"),
    ]
    
    all_pass = True
    for name, cmd in checks:
        result = run_cmd(cmd)
        status = "✅ PASS" if result.returncode == 0 else "❌ FAIL"
        if result.returncode != 0:
            all_pass = False
        print(f"  {status} {name}")
    
    if all_pass:
        print("\n🎉 All verification checks passed!")
        return 0
    else:
        print("\n⚠️ Some checks failed. Review above.")
        return 1


def cmd_auto_mode(args):
    """Run Auto Mode: User planning selection → Full automated pipeline"""
    # Import and run auto_mode
    sys.path.insert(0, str(PLATFORM_ROOT / "scripts"))
    from auto_mode import main as auto_mode_main
    
    # Convert args to sys.argv format for auto_mode
    sys.argv = [
        "auto_mode",
        "--project", args.project,
        "--path", args.path,
        "--type", args.type,
        "--budget", str(args.budget),
        "--max-iterations", str(args.max_iterations),
        "--chat-id", args.chat_id or ""
    ]
    if args.template:
        sys.argv.extend(["--template", args.template])
    
    return auto_mode_main()

def main():
    parser = argparse.ArgumentParser(description="Universal AI Platform CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # bootstrap
    p_bootstrap = subparsers.add_parser("bootstrap", help="Bootstrap new project")
    p_bootstrap.add_argument("--project", required=True, help="Project name")
    p_bootstrap.add_argument("--path", required=True, help="Project path")
    p_bootstrap.add_argument("--desc", default="", help="Project description")
    p_bootstrap.add_argument("--budget", type=int, default=20000, help="Monthly budget in KRW")
    p_bootstrap.set_defaults(func=cmd_bootstrap)
    
    # onboard
    p_onboard = subparsers.add_parser("onboard", help="Onboard to Paperclip/Agora/Speckit")
    p_onboard.set_defaults(func=cmd_onboard)
    
    # daemon
    p_daemon = subparsers.add_parser("daemon", help="Manage gateways")
    p_daemon.add_argument("action", choices=["start", "stop", "status"], help="Action")
    p_daemon.set_defaults(func=cmd_daemon)
    
    # status
    p_status = subparsers.add_parser("status", help="Show platform status")
    p_status.set_defaults(func=cmd_status)
    
    # verify
    p_verify = subparsers.add_parser("verify", help="Run verification checks")
    p_verify.set_defaults(func=cmd_verify)
    
    # auto-mode
    p_auto = subparsers.add_parser("auto-mode", help="Run Auto Mode: User planning → Full automated pipeline")
    p_auto.add_argument("--project", required=True, help="Project name")
    p_auto.add_argument("--path", required=True, help="Project path")
    p_auto.add_argument("--type", choices=["web", "api", "cli", "ml", "drone", "multi-agent"], default="web", help="Project type")
    p_auto.add_argument("--budget", type=int, default=50000, help="Budget in KRW")
    p_auto.add_argument("--max-iterations", type=int, default=5, help="Max test/error-fix iterations")
    p_auto.add_argument("--chat-id", default="", help="Telegram chat ID for notifications")
    p_auto.add_argument("--template", help="Pre-select template (for non-interactive)")
    p_auto.set_defaults(func=cmd_auto_mode)
    
    args = parser.parse_args()
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())