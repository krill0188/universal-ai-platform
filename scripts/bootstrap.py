#!/usr/bin/env python3
"""
Universal AI Engineering Platform - Project Bootstrap
Usage: python bootstrap.py --project NAME --path PATH --desc "Description" [--budget KRW]
"""

import argparse
import subprocess
import os
import shutil
import json
import yaml
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

class UniversalBootstrap:
    def __init__(self, args):
        self.args = args
        self.platform_root = Path(__file__).parent.parent  # .universal-ai-platform/
        self.templates_dir = self.platform_root / "templates"
        self.lib_dir = self.platform_root / "lib"
        self.skills_dir = self.platform_root / "skills"
        
        # Jinja2 환경
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        
        # 컨텍스트 구성
        self.ctx = self.build_context(args)
    
    def build_context(self, args):
        """템플릿 컨텍스트 구성"""
        import re
        name = args.project
        path = Path(args.path).expanduser().resolve()
        desc = args.desc or f"Auto-generated project: {name}"
        budget = args.budget * 100 if args.budget else 1000000  # KRW → cents
        
        # 이슈 접두사: 프로젝트명에서 영문자만 추출, 대문자, 3-5자
        prefix = re.sub(r'[^A-Za-z]', '', name).upper()[:5]
        if len(prefix) < 2:
            prefix = "PRJ"
        
        return {
            "project_name": name,
            "project_path": str(path),
            "project_desc": desc,
            "project_budget_krw": budget,
            "project_budget_cents": budget,
            "issue_prefix": prefix,
            "paperclip_url": "http://localhost:7979/api",
            "paperclip_port": 7979,
            "company_id": "",  # 생성 후 채워짐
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
            "paperclip_url": "http://localhost:7979/api",
            "paperclip_port": 7979,
            "issue_prefix": prefix,
            "coder_model": "thinkingmachines/inkling-small:free",
            "architect_model": "google/gemma-4-31b-it:free",
            "researcher_model": "qwen/qwen3.8-27b:free",
            "reviewer_model": "thinkingmachines/inkling-small:free",
            "tester_model": "thinkingmachines/inkling-small:free",
            "orchestrator_model": "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free",
            "planner_model": "google/gemma-4-31b-it:free",
            "docwriter_model": "thinkingmachines/inkling-small:free",
            "memorykeeper_model": "nvidia/nemotron-3.5-embed-8b",
            "team_name": f"{name}-Team",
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
            },
            "paperclip_port": 3001,
            "paperclip_db": "embedded-postgres",
        }
    
    def render_template(self, template_path: str, output_path: Path):
        """템플릿 렌더링"""
        template = self.jinja_env.get_template(template_path)
        content = template.render(**self.ctx)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content)
        print(f"  ✅ {output_path.relative_to(self.project_path)}")
    
    def copy_lib_files(self, dest: Path):
        """공통 라이브러리 복사 (템플릿 아님)"""
        lib_dest = dest / ".hermes" / "governance"
        lib_dest.mkdir(parents=True, exist_ok=True)
        for f in ["paperclip_client.py", "platform_integrator.py", 
                  "multi_bot_gateway.py", "telegram_paperclip_gateway.py"]:
            shutil.copy(self.lib_dir / f, lib_dest / f)
            print(f"  ✅ {f}")
    
    def copy_skills(self, dest: Path):
        """스킬 디렉토리 복사"""
        skills_dest = dest / ".hermes" / "skills"
        if self.skills_dir.exists():
            shutil.copytree(self.skills_dir, skills_dest, dirs_exist_ok=True)
            print(f"  ✅ skills/ copied")
    
    def run_command(self, cmd, cwd=None, env=None):
        """명령 실행"""
        env = env or os.environ.copy()
        result = subprocess.run(cmd, shell=True, cwd=cwd, env=env, 
                               capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ {cmd}\n{result.stderr}")
            return False
        return True
    
    def bootstrap(self):
        """메인 부트스트랩 실행"""
        project_path = Path(self.ctx["project_path"])
        project_path.mkdir(parents=True, exist_ok=True)
        self.project_path = project_path
        
        print(f"\n🚀 Bootstrapping: {self.ctx['project_name']}")
        print(f"   Path: {project_path}")
        print(f"   Budget: {self.ctx['project_budget_krw']:,} KRW/month")
        
        # 1. 프로젝트 디렉토리 구조 생성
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
        
        # 2. 템플릿 렌더링
        print("\n📝 Rendering templates...")
        templates = [
            # Hermes global
            ("hermes/config.yaml.j2", project_path / ".hermes" / "config.yaml"),
            ("hermes/telegram_bots.yaml.j2", project_path / ".hermes" / "telegram_bots.yaml"),
            
            # Project governance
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
            
            # Speckit
            ("project/.speckit/llm_providers.yaml.j2",
             project_path / ".speckit/llm_providers.yaml"),
            ("project/.speckit/routing_rules.yaml.j2",
             project_path / ".speckit/routing_rules.yaml"),
            
            # Speckit Profiles (9개)
            *[ (f"project/.hermes/speckit/profiles/{role}/llm_providers.yaml.j2",
                project_path / f".hermes/speckit/profiles/{role}/llm_providers.yaml")
               for role in ["coder", "architect", "researcher", "reviewer",
                           "tester", "orchestrator", "planner", "docwriter", "memorykeeper"] ],
            
            # Agora
            ("project/.agora/team.json.j2",
             project_path / ".agora/team.json"),
            *[ (f"project/.agora/workers/{role}.json.j2",
                project_path / f".agora/workers/{role}.json")
               for role in ["leader", "architect", "developer", "reviewer",
                           "tester", "devops", "researcher", "writer"] ],
            
            # Specs & SOUL
            ("project/.specs/tasks.md.j2", project_path / ".specs/tasks.md"),
            ("project/SOUL.md.j2", project_path / "SOUL.md"),
            ("project/.hermes/governance/config.json.j2",
             project_path / ".hermes/governance/config.json"),
        ]
        
        for tmpl, out in templates:
            try:
                self.render_template(tmpl, out)
            except Exception as e:
                print(f"  ⚠️ Template not found: {tmpl} - {e}")
        
        # 3. 라이브러리 복사
        print("\n📦 Copying libraries...")
        self.copy_lib_files(project_path)
        
        # 4. 스킬 복사
        print("\n🎓 Copying skills...")
        self.copy_skills(project_path)
        
        # 4. Paperclip 조직 생성
        print("\n🏢 Creating Paperclip organization...")
        if self.run_command("hermes paperclip onboard -y --run"):
            print("  ✅ Paperclip organization created")
        
        # 5. Agora 팀 생성
        print("\n👥 Creating Agora team...")
        team_name = self.ctx["team_name"]
        self.run_command(f"hermes agora create_team --name {team_name} --project {self.ctx['project_name']}")
        for role, model in [
            ("leader", "orchestrator"), ("architect", "architect"),
            ("developer", "coder"), ("reviewer", "reviewer"),
            ("tester", "tester"), ("devops", "devops"),
            ("researcher", "researcher"), ("writer", "docwriter")
        ]:
            self.run_command(f"hermes agora create_worker --team {team_name} --role {role} --model {model}")
        
        # 6. Speckit 초기화
        print("\n📐 Initializing Speckit...")
        self.run_command(f"cd {self.ctx['project_path']} && hermes speckit init --project {self.ctx['project_name']}")
        
        # 5. Phase Control 스킬 활성화
        print("\n⚙️ Enabling Phase Control...")
        self.run_command("hermes skill enable phase-control")
        self.run_command("hermes skill enable speckit-workflow")
        
        # 6. 크론 등록
        print("\n⏰ Registering Self-Learning crons...")
        self.setup_crons()
        
        # 7. 라이브러리/스킬 복사 (프로젝트 로컬)
        self.copy_lib_files(project_path)
        self.copy_skills(project_path)
        
        print(f"\n🎉 Bootstrap complete for {self.ctx['project_name']}!")
        print(f"   Project: {project_path}")
        print(f"   Next: cd {project_path} && ./scripts/start_daemons.sh")
    
    def setup_crons(self):
        """Self-Learning 크론 등록"""
        crons = self.ctx["crons"]
        project = self.ctx["project_name"]
        
        cron_entries = [
            f"{crons['bg_reviewer']} cd {self.ctx['project_path']} && python3 ~/.hermes/skills/self-learning/background-reviewer/scripts/background_reviewer.py --project {project}",
            f"{crons['vector_knowledge']} cd {self.ctx['project_path']} && python3 ~/.hermes/skills/self-learning/vector-knowledge/scripts/vector_knowledge.py --project {project} --incremental",
            f"{crons['exp_replay']} cd {self.ctx['project_path']} && python3 ~/.hermes/skills/self-learning/experience-replay/scripts/experience_replay.py --max-age 30",
            f"{crons['prompt_opt']} cd {self.ctx['project_path']} && python3 ~/.hermes/skills/self-learning/prompt-optimizer/scripts/prompt_optimizer.py --generations 5",
            f"{crons['learning_loop']} cd {self.ctx['project_path']} && python3 ~/.hermes/skills/self-learning/learning-loop/scripts/learning_loop.py --target {project}",
            f"{crons['skill_ws']} cd {self.ctx['project_path']} && python3 ~/.hermes/skills/self-learning/skill-workshop/scripts/skill_workshop.py --sync",
        ]
        
        # 기존 crontab 백업 후 추가
        current = subprocess.run("crontab -l", shell=True, capture_output=True, text=True).stdout
        new_cron = current + "\n# Universal AI Platform - Self-Learning\n" + "\n".join(cron_entries) + "\n"
        subprocess.run(f'echo "{new_cron}" | crontab -', shell=True)
        print("  ✅ Crontab updated")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Universal AI Platform Bootstrap")
    parser.add_argument("--project", required=True, help="Project name")
    parser.add_argument("--path", required=True, help="Project path")
    parser.add_argument("--desc", default="", help="Project description")
    parser.add_argument("--budget", type=int, default=10000, help="Monthly budget in KRW (default: 10000)")
    args = parser.parse_args()
    
    bootstrap = UniversalBootstrap(args)
    bootstrap.bootstrap()