#!/usr/bin/env python3
"""
Hermes-Speckit-Paperclip Integration Layer
Binds Hermes runtime, Speckit workflows, Agora teams to Paperclip governance.

This module provides the universal integration that ALL projects use.
"""

import os
import json
import subprocess
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime

from paperclip_client import PaperclipClient, Company, get_client


# ==================== Configuration ====================

PLATFORM_ROOT = Path(os.environ.get("HERMES_PLATFORM_ROOT", "/Users/amaster/.hermes"))
PROJECTS_ROOT = Path(os.environ.get("HERMES_PROJECTS_ROOT", "/Users/amaster/projectm"))
PAPERCLIP_URL = os.environ.get("PAPERCLIP_API_URL", "http://localhost:3001/api")

# Speckit 9 profiles
SPECKIT_PROFILES = [
    "orchestrator",
    "planner", 
    "researcher",
    "architect",
    "coder",
    "reviewer",
    "tester",
    "docwriter",
    "memorykeeper",
]

# Agora 8 roles
AGORA_ROLES = [
    "leader",
    "architect",
    "developer", 
    "reviewer",
    "tester",
    "devops",
    "researcher",
    "writer",
]


@dataclass
class ProjectContext:
    """Context for a project within the platform."""
    company_id: str
    company_name: str
    project_name: str
    project_path: Path
    speckit_profiles: List[str]
    agora_roles: List[str]
    budget_cents: int
    metadata: Dict
    created_at: str
    
    @classmethod
    def from_company(cls, company: Company, project_name: str, project_path: Path, 
                     budget_cents: int = 1000000, **kwargs) -> "ProjectContext":
        return cls(
            company_id=company.id,
            company_name=company.name,
            project_name=project_name,
            project_path=project_path,
            speckit_profiles=SPECKIT_PROFILES.copy(),
            agora_roles=AGORA_ROLES.copy(),
            budget_cents=budget_cents,
            metadata=kwargs,
            created_at=datetime.utcnow().isoformat() + "Z",
        )


class PlatformIntegrator:
    """
    Universal integrator: Paperclip ↔ Hermes ↔ Speckit ↔ Agora
    
    Usage:
        integrator = PlatformIntegrator()
        ctx = integrator.bootstrap_project("MyProject", "/path/to/project")
        integrator.bind_agora_team(ctx)
        integrator.bind_speckit_profiles(ctx)
    """
    
    def __init__(self, paperclip_url: str = PAPERCLIP_URL):
        self.client = get_client(paperclip_url)
        self.platform_root = PLATFORM_ROOT
        self.projects_root = PROJECTS_ROOT
    
    def verify_platform(self) -> Dict:
        """Verify all platform components are operational."""
        health = self.client.health_check()
        session = self.client.get_session()
        companies = self.client.list_companies()
        
        return {
            "paperclip": {
                "healthy": health.get("status") == "ok",
                "commit": health.get("commit"),
                "session": session.get("user", {}).get("id"),
            },
            "companies_count": len(companies),
            "platform_root": str(self.platform_root),
            "projects_root": str(self.projects_root),
        }
    
    def bootstrap_project(
        self,
        project_name: str,
        project_path: Optional[str] = None,
        description: str = "",
        budget_monthly_cents: int = 1000000,  # 10,000 KRW
        issue_prefix: Optional[str] = None,
        speckit_profiles: Optional[List[str]] = None,
        agora_roles: Optional[List[str]] = None,
    ) -> ProjectContext:
        """
        Bootstrap a new project with full platform integration:
        1. Ensure company exists in Paperclip
        2. Create project directory structure
        3. Generate Speckit profile configs
        4. Register Agora team
        5. Set up Phase Control + Approval Gates
        """
        path = Path(project_path) if project_path else self.projects_root / project_name
        path.mkdir(parents=True, exist_ok=True)
        
        # 1. Ensure company in Paperclip
        company = self.client.ensure_company(
            name=project_name,
            description=description or f"Auto-created project: {project_name}",
            issue_prefix=issue_prefix or project_name.upper().replace("-", "")[:10],
            budget_monthly_cents=budget_monthly_cents,
        )
        
        # 2. Create project context
        ctx = ProjectContext.from_company(
            company=company,
            project_name=project_name,
            project_path=path,
            budget_cents=budget_monthly_cents,
            description=description,
        )
        
        if speckit_profiles:
            ctx.speckit_profiles = speckit_profiles
        if agora_roles:
            ctx.agora_roles = agora_roles
        
        # 3. Generate project structure
        self._create_project_structure(ctx)
        
        # 4. Generate Speckit configs
        self._generate_speckit_configs(ctx)
        
        # 5. Register Agora team
        self._register_agora_team(ctx)
        
        # 6. Create governance config
        self._create_governance_config(ctx)
        
        # 7. Save context
        self._save_context(ctx)
        
        print(f"✅ Project '{project_name}' bootstrapped under company '{company.name}' (ID: {company.id})")
        print(f"   Path: {path}")
        print(f"   Budget: {budget_monthly_cents/100:,.0f} KRW/month")
        print(f"   Speckit profiles: {len(ctx.speckit_profiles)}")
        print(f"   Agora roles: {len(ctx.agora_roles)}")
        
        return ctx
    
    def _create_project_structure(self, ctx: ProjectContext) -> None:
        """Create standard project directory structure."""
        dirs = [
            ".specs",
            "src",
            "tests", 
            "docs",
            "config",
            "scripts",
            ".hermes",
            ".hermes/governance",
            ".speckit",
            ".agora",
        ]
        for d in dirs:
            (ctx.project_path / d).mkdir(parents=True, exist_ok=True)
    
    def _generate_speckit_configs(self, ctx: ProjectContext) -> None:
        """Generate Speckit 9-profile configuration files."""
        speckit_dir = ctx.project_path / ".speckit"
        speckit_dir.mkdir(exist_ok=True)
        
        # llm_providers.yaml for this project
        providers_config = {
            "profiles": {},
            "routing_rules": {
                "coder": {"primary": "thinkingmachines/inkling-small:free", "fallback": ["qwen/qwen3.8-27b:free", "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"]},
                "architect": {"primary": "google/gemma-4-31b-it:free", "fallback": ["openrouter/nvidia/nemotron-3-ultra-550b-a55b:free", "thinkingmachines/inkling-small:free"]},
                "researcher": {"primary": "qwen/qwen3.8-27b:free", "fallback": ["google/gemma-4-31b-it:free", "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"]},
                "orchestrator": {"primary": "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free", "fallback": ["google/gemma-4-31b-it:free"]},
                "planner": {"primary": "google/gemma-4-31b-it:free", "fallback": ["openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"]},
                "reviewer": {"primary": "thinkingmachines/inkling-small:free", "fallback": ["qwen/qwen3.8-27b:free"]},
                "tester": {"primary": "thinkingmachines/inkling-small:free", "fallback": ["google/gemma-4-31b-it:free"]},
                "docwriter": {"primary": "thinkingmachines/inkling-small:free", "fallback": ["qwen/qwen3.8-27b:free"]},
                "memorykeeper": {"primary": "nvidia/nemotron-3.5-embed-8b", "fallback": ["nvidia/nemotron-3.5-rerank-8b"]},
            },
            "defaults": {
                "provider": "openrouter",
                "free_only": True,
            }
        }
        
        for profile in ctx.speckit_profiles:
            providers_config["profiles"][profile] = {
                "model": providers_config["routing_rules"].get(profile, {}).get("primary", "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"),
                "provider": "openrouter",
            }
        
        (speckit_dir / "llm_providers.yaml").write_text(
            json.dumps(providers_config, indent=2)
        )
        
        # routing_rules.yaml
        routing_rules = {
            "routing_rules": providers_config["routing_rules"],
            "defaults": providers_config["defaults"]
        }
        (speckit_dir / "routing_rules.yaml").write_text(
            json.dumps(routing_rules, indent=2)
        )
        
        # SOUL.md for project
        soul_content = f"""# {ctx.project_name} - Project SOUL

## Purpose
{ctx.metadata.get('description', 'Auto-generated project')}

## Governance
- Company: {ctx.company_name} ({ctx.company_id})
- Budget: {ctx.budget_cents/100:,.0f} KRW/month
- Paperclip: {PAPERCLIP_URL}

## Speckit Profiles (9)
{chr(10).join(f"- {p}" for p in ctx.speckit_profiles)}

## Agora Roles (8)
{chr(10).join(f"- {r}" for r in ctx.agora_roles)}

## SpecKit Workflow
- 7단계: Clarify → Analyze → Plan → Spec → Tasks → Execute → Verify
- DoD 자동 검증
- Phase Control + Handoff + Approval Gates 활성화

## Self-Learning Pipeline (7 skills)
- Skill Workshop (OpenClaw)
- Background Reviewer (10iter/24h)
- Prompt Optimizer (DSPy BootstrapFewShot)
- Vector Knowledge (FAISS+NIM embed-8b)
- Experience Replay (SumTree)
- Learning Loop (cross-agent transfer)
- Fine-Tuner (LoRA/QLoRA simulation)

---
*Auto-generated by PlatformIntegrator at {datetime.utcnow().isoformat()}Z*
"""
        (ctx.project_path / "SOUL.md").write_text(soul_content)
        
        # tasks.md template
        tasks_template = f"""# {ctx.project_name} - Tasks (SpecKit)

## Phase 1: Initial Planning
- [ ] T-01: Requirements clarification
- [ ] T-02: Architecture design
- [ ] T-03: Task breakdown

## Phase 2: Development
- [ ] T-04: Core implementation
- [ ] T-05: Testing
- [ ] T-06: Documentation

## Phase 3: Integration
- [ ] T-07: Integration testing
- [ ] T-08: Deployment preparation

## Governance
- All tasks require Paperclip budget approval if > 100,000 KRW
- Phase transitions require approval gate
- QA mandatory before phase completion

---
*Template - customize for your project*
"""
        (ctx.project_path / ".specs" / "tasks.md").write_text(tasks_template)
        
        # Create 9 profile directories with llm_providers.yaml
        for profile in ctx.speckit_profiles:
            profile_dir = ctx.project_path / ".speckit" / "profiles" / profile
            profile_dir.mkdir(parents=True, exist_ok=True)
            
            # Each profile gets its own llm_providers.yaml
            # In practice, the main routing_rules.yaml in .speckit/ is used
    
    def _register_agora_team(self, ctx: ProjectContext) -> None:
        """Register Agora team for this project."""
        agora_dir = ctx.project_path / ".agora"
        agora_dir.mkdir(exist_ok=True)
        
        team_config = {
            "name": f"{ctx.project_name}-team",
            "project_id": ctx.company_id,
            "roles": ctx.agora_roles,
            "paperclip_company": ctx.company_id,
            "created_at": ctx.created_at,
        }
        (agora_dir / "team.json").write_text(json.dumps(team_config, indent=2))
        
        # Create role worker configs
        for role in ctx.agora_roles:
            role_models = {
                "leader": "orchestrator",
                "architect": "architect",
                "developer": "coder",
                "reviewer": "reviewer",
                "tester": "tester",
                "devops": "devops",
                "researcher": "researcher",
                "writer": "docwriter",
            }
            worker_config = {
                "name": f"{ctx.project_name}-{role}",
                "role": role,
                "project": ctx.project_name,
                "company_id": ctx.company_id,
                "model": role_models.get(role, "inherited"),
                "profile_dir": str(self.platform_root / "profiles" / f"{ctx.project_name}-{role}"),
            }
            (agora_dir / f"{role}.json").write_text(json.dumps(worker_config, indent=2))
    
    def _create_governance_config(self, ctx: ProjectContext) -> None:
        """Create governance configuration linking to Paperclip."""
        gov_dir = ctx.project_path / ".hermes" / "governance"
        gov_dir.mkdir(parents=True, exist_ok=True)
        
        config = {
            "paperclip": {
                "url": PAPERCLIP_URL,
                "company_id": ctx.company_id,
                "company_name": ctx.company_name,
                "project_name": ctx.project_name,
            },
            "approval_gates": {
                "phase_transition": True,
                "budget_threshold_cents": 100000,  # 1,000 KRW
                "high_risk_operations": True,
            },
            "budget": {
                "monthly_cents": ctx.budget_cents,
                "auto_approval_under_cents": 50000,  # 500 KRW
            },
            "audit": {
                "enabled": True,
                "log_level": "info",
            },
            "phase_control": {
                "enabled": True,
                "handoff_required": True,
                "parallel_groups": True,
            },
        }
        (gov_dir / "config.json").write_text(json.dumps(config, indent=2))
    
    def _save_context(self, ctx: ProjectContext) -> None:
        """Save project context for future reference."""
        context_dir = self.platform_root / "context" / "projects"
        context_dir.mkdir(parents=True, exist_ok=True)
        
        ctx_dict = asdict(ctx)
        ctx_dict["project_path"] = str(ctx.project_path)
        (context_dir / f"{ctx.project_name}.json").write_text(
            json.dumps(ctx_dict, indent=2, ensure_ascii=False)
        )
    
    def get_project_context(self, project_name: str) -> Optional[ProjectContext]:
        """Load saved project context."""
        context_file = self.platform_root / "context" / "projects" / f"{project_name}.json"
        if not context_file.exists():
            return None
        data = json.loads(context_file.read_text())
        data["project_path"] = Path(data["project_path"])
        return ProjectContext(**data)
    
    def list_projects(self) -> List[ProjectContext]:
        """List all registered projects."""
        context_dir = self.platform_root / "context" / "projects"
        if not context_dir.exists():
            return []
        projects = []
        for f in context_dir.glob("*.json"):
            try:
                data = json.loads(f.read_text())
                data["project_path"] = Path(data["project_path"])
                projects.append(ProjectContext(**data))
            except Exception:
                pass
        return projects
    
    def request_budget_approval(
        self, 
        project_name: str, 
        amount_cents: int, 
        title: str, 
        description: str,
    ) -> Dict:
        """Request budget approval via Paperclip."""
        ctx = self.get_project_context(project_name)
        if not ctx:
            raise ValueError(f"Project {project_name} not found")
        
        approval = self.client.request_budget_approval(
            company_id=ctx.company_id,
            amount_cents=amount_cents,
            title=title,
            description=description,
            requested_by=f"agent:{project_name}",
        )
        return asdict(approval)
    
    def check_approval_status(self, project_name: str, approval_id: str) -> Dict:
        """Check approval gate status."""
        approval = self.client.get_approval(approval_id)
        return asdict(approval)
    
    def get_audit_trail(self, project_name: str, limit: int = 50) -> List[Dict]:
        """Get audit trail for project."""
        ctx = self.get_project_context(project_name)
        if not ctx:
            raise ValueError(f"Project {project_name} not found")
        
        entries = self.client.get_audit_log(company_id=ctx.company_id, limit=limit)
        return [asdict(e) for e in entries]


# ==================== CLI ====================

def main():
    import sys
    
    integrator = PlatformIntegrator()
    
    if len(sys.argv) < 2:
        print("Usage: python platform_integrator.py <command> [args...]")
        print("Commands: verify, bootstrap, list, context, budget-approval, audit")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "verify":
        result = integrator.verify_platform()
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif cmd == "bootstrap":
        if len(sys.argv) < 3:
            print("Usage: bootstrap <project_name> [project_path] [budget_krw]")
            sys.exit(1)
        name = sys.argv[2]
        path = sys.argv[3] if len(sys.argv) > 3 else None
        budget = int(sys.argv[4]) * 100 if len(sys.argv) > 4 else 1000000
        integrator.bootstrap_project(name, path, budget_monthly_cents=budget)
    
    elif cmd == "list":
        projects = integrator.list_projects()
        for p in projects:
            print(f"  {p.project_name}: {p.project_path} (company: {p.company_name})")
    
    elif cmd == "context":
        if len(sys.argv) < 3:
            print("Usage: context <project_name>")
            sys.exit(1)
        ctx = integrator.get_project_context(sys.argv[2])
        if ctx:
            print(json.dumps({k: str(v) if isinstance(v, Path) else v for k, v in asdict(ctx).items()}, indent=2, ensure_ascii=False))
        else:
            print("Not found")
    
    elif cmd == "budget-approval":
        if len(sys.argv) < 6:
            print("Usage: budget-approval <project_name> <amount_krw> <title> <description>")
            sys.exit(1)
        result = integrator.request_budget_approval(
            sys.argv[2], int(sys.argv[3]) * 100, sys.argv[4], sys.argv[5]
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif cmd == "audit":
        if len(sys.argv) < 3:
            print("Usage: audit <project_name> [limit]")
            sys.exit(1)
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 50
        trail = integrator.get_audit_trail(sys.argv[2], limit)
        print(json.dumps(trail, indent=2, ensure_ascii=False))
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()