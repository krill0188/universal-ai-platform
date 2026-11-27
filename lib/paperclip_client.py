#!/usr/bin/env python3
"""
Paperclip Client Library
Universal client for all projects to interact with Paperclip governance server.

Usage:
    from paperclip_client import PaperclipClient, get_client
    
    client = get_client("http://localhost:3001/api")
    companies = client.list_companies()
    company = client.create_company(name="MyProject", description="...")
    budget = client.get_budget(company_id)
    approval = client.request_budget_approval(company_id, amount_cents=100000)
"""

import os
import json
import requests
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

PAPERCLIP_DEFAULT_URL = os.environ.get("PAPERCLIP_API_URL", "http://localhost:3001/api")
PAPERCLIP_TIMEOUT = int(os.environ.get("PAPERCLIP_TIMEOUT", "30"))


@dataclass
class Company:
    id: str
    name: str
    description: Optional[str]
    status: str
    issue_prefix: str
    budget_monthly_cents: int
    spent_monthly_cents: int
    default_responsible_user_id: str
    require_board_approval_for_new_agents: bool
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: Dict) -> "Company":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            description=data.get("description"),
            status=data.get("status", "active"),
            issue_prefix=data.get("issuePrefix", ""),
            budget_monthly_cents=data.get("budgetMonthlyCents", 0),
            spent_monthly_cents=data.get("spentMonthlyCents", 0),
            default_responsible_user_id=data.get("defaultResponsibleUserId", ""),
            require_board_approval_for_new_agents=data.get("requireBoardApprovalForNewAgents", False),
            created_at=data.get("createdAt", ""),
            updated_at=data.get("updatedAt", ""),
        )


@dataclass
class BudgetInfo:
    company_id: str
    monthly_cents: int
    spent_cents: int
    remaining_cents: int
    currency: str = "KRW"

    @classmethod
    def from_dict(cls, data: Dict) -> "BudgetInfo":
        return cls(
            company_id=data.get("companyId", ""),
            monthly_cents=data.get("monthlyCents", 0),
            spent_cents=data.get("spentCents", 0),
            remaining_cents=data.get("remainingCents", 0),
            currency=data.get("currency", "KRW"),
        )


@dataclass
class ApprovalGate:
    id: str
    company_id: str
    type: str
    title: str
    description: str
    status: str  # pending, approved, rejected
    requested_by: str
    requested_at: str
    decided_by: Optional[str] = None
    decided_at: Optional[str] = None
    decision_reason: Optional[str] = None
    payload: Dict = None

    @classmethod
    def from_dict(cls, data: Dict) -> "ApprovalGate":
        return cls(
            id=data.get("id", ""),
            company_id=data.get("companyId", ""),
            type=data.get("type", ""),
            title=data.get("title", "") or data.get("payload", {}).get("title", ""),
            description=data.get("description", "") or data.get("payload", {}).get("description", ""),
            status=data.get("status", "pending"),
            requested_by=data.get("requestedByUserId", "") or data.get("requestedByAgentId", ""),
            requested_at=data.get("createdAt", ""),
            decided_by=data.get("decidedByUserId"),
            decided_at=data.get("decidedAt"),
            decision_reason=data.get("decisionNote"),
            payload=data.get("payload", {}),
        )


@dataclass
class AuditEntry:
    id: str
    company_id: str
    actor_id: str
    action: str
    resource_type: str
    resource_id: str
    metadata: Dict
    timestamp: str

    @classmethod
    def from_dict(cls, data: Dict) -> "AuditEntry":
        return cls(
            id=data.get("id", ""),
            company_id=data.get("companyId", ""),
            actor_id=data.get("actorId", ""),
            action=data.get("action", ""),
            resource_type=data.get("resourceType", ""),
            resource_id=data.get("resourceId", ""),
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp", ""),
        )


class PaperclipClient:
    """
    Universal Paperclip Governance API Client.
    All projects should use this client for governance operations.
    """
    
    def __init__(
        self,
        base_url: str = PAPERCLIP_DEFAULT_URL,
        timeout: int = PAPERCLIP_TIMEOUT,
        api_key: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({"Authorization": f"Bearer {api_key}"})
        self.session.headers.update({"Content-Type": "application/json"})
    
    def _request(
        self, method: str, endpoint: str, **kwargs
    ) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", self.timeout)
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response
    
    def _get_json(self, method: str, endpoint: str, **kwargs) -> Dict:
        response = self._request(method, endpoint, **kwargs)
        if response.status_code == 204:
            return {}
        return response.json()
    
    # ==================== Health ====================
    
    def health_check(self) -> Dict:
        """Check if Paperclip server is healthy."""
        return self._get_json("GET", "/liveness")
    
    def readiness_check(self) -> Dict:
        """Check if Paperclip server is ready."""
        return self._get_json("GET", "/ready")
    
    def full_health(self) -> Dict:
        """Get full health status including version, deployment mode, etc."""
        return self._get_json("GET", "/health")
    
    def get_session(self) -> Dict:
        """Get current board session (authentication context)."""
        return self._get_json("GET", "/auth/get-session")
    
    # ==================== Companies (Organizations) ====================
    
    def list_companies(self) -> List[Company]:
        """List all companies/organizations."""
        data = self._get_json("GET", "/companies")
        return [Company.from_dict(c) for c in data]
    
    def get_company(self, company_id: str) -> Company:
        """Get a specific company by ID."""
        data = self._get_json("GET", f"/companies/{company_id}")
        return Company.from_dict(data)
    
    def create_company(
        self,
        name: str,
        description: Optional[str] = None,
        issue_prefix: Optional[str] = None,
        budget_monthly_cents: int = 0,
        require_board_approval_for_new_agents: bool = False,
    ) -> Company:
        """Create a new company/organization."""
        payload = {"name": name}
        if description:
            payload["description"] = description
        if issue_prefix:
            payload["issuePrefix"] = issue_prefix.upper()[:10]
        if budget_monthly_cents > 0:
            payload["budgetMonthlyCents"] = budget_monthly_cents
        if require_board_approval_for_new_agents:
            payload["requireBoardApprovalForNewAgents"] = True
        
        data = self._get_json("POST", "/companies", json=payload)
        return Company.from_dict(data)
    
    def update_company(self, company_id: str, **kwargs) -> Company:
        """Update company settings."""
        # Map Python snake_case to API camelCase
        field_map = {
            "name": "name",
            "description": "description",
            "issue_prefix": "issuePrefix",
            "budget_monthly_cents": "budgetMonthlyCents",
            "require_board_approval_for_new_agents": "requireBoardApprovalForNewAgents",
            "status": "status",
        }
        payload = {field_map[k]: v for k, v in kwargs.items() if k in field_map}
        data = self._get_json("PATCH", f"/companies/{company_id}", json=payload)
        return Company.from_dict(data)
    
    def delete_company(self, company_id: str) -> bool:
        """Delete a company (requires board approval if configured)."""
        self._request("DELETE", f"/companies/{company_id}")
        return True
    
    # ==================== Budget ====================
    
    def get_budget(self, company_id: str) -> BudgetInfo:
        """Get budget allocation and spending for a company."""
        data = self._get_json("GET", f"/companies/{company_id}/costs/summary")
        return BudgetInfo.from_dict(data)
    
    def set_budget(self, company_id: str, monthly_cents: int) -> BudgetInfo:
        """Set monthly budget for a company."""
        data = self._get_json(
            "POST",
            f"/companies/{company_id}/costs/subscriptions",
            json={"monthlyCents": monthly_cents, "currency": "KRW"},
        )
        return BudgetInfo.from_dict(data)
    
    def request_budget_approval(
        self,
        company_id: str,
        amount_cents: int,
        title: str,
        description: str,
        requested_by: str = "auto-agent",
        issue_ids: Optional[List[str]] = None,
    ) -> ApprovalGate:
        """Request budget approval gate (creates an approval in Paperclip)."""
        data = self._get_json(
            "POST",
            f"/companies/{company_id}/approvals",
            json={
                "type": "budget_override_required",
                "title": title,
                "description": description,
                "payload": {
                    "amountCents": amount_cents,
                    "currency": "KRW",
                },
                "issueIds": issue_ids or [],
            },
        )
        return ApprovalGate.from_dict(data)
    
    # ==================== Approval Gates ====================
    
    def list_approvals(
        self, 
        company_id: str,
        status: Optional[str] = None,
    ) -> List[ApprovalGate]:
        """List pending approval gates for a company."""
        query = f"/companies/{company_id}/approvals"
        if status:
            query += f"?status={status}"
        data = self._get_json("GET", query)
        return [ApprovalGate.from_dict(a) for a in data]
    
    def get_approval(self, approval_id: str) -> ApprovalGate:
        """Get a specific approval gate."""
        data = self._get_json("GET", f"/approvals/{approval_id}")
        return ApprovalGate.from_dict(data)
    
    def decide_approval(
        self,
        approval_id: str,
        decision: str,  # "approve" or "reject"
        decided_by: str,
        reason: Optional[str] = None,
    ) -> ApprovalGate:
        """Approve or reject a pending approval gate."""
        endpoint = f"/approvals/{approval_id}/{'approve' if decision == 'approve' else 'reject'}"
        data = self._get_json(
            "POST",
            endpoint,
            json={"decisionNote": reason} if reason else {},
        )
        return ApprovalGate.from_dict(data)
    
    # ==================== Audit Logs ====================
    
    def get_audit_log(
        self,
        company_id: Optional[str] = None,
        actor_id: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[AuditEntry]:
        """Retrieve audit log entries."""
        params = [f"limit={limit}", f"offset={offset}"]
        if company_id:
            params.append(f"companyId={company_id}")
        if actor_id:
            params.append(f"actorId={actor_id}")
        if action:
            params.append(f"action={action}")
        query = "?" + "&".join(params)
        data = self._get_json("GET", f"/audit{query}")
        return [AuditEntry.from_dict(a) for a in data]
    
    # ==================== Context Helpers ====================
    
    def ensure_company(
        self,
        name: str,
        description: str = "",
        issue_prefix: Optional[str] = None,
        budget_monthly_cents: int = 1000000,  # 10,000 KRW default
    ) -> Company:
        """Get existing company or create new one (idempotent)."""
        companies = self.list_companies()
        for c in companies:
            if c.name.lower() == name.lower():
                return c
        return self.create_company(
            name=name,
            description=description,
            issue_prefix=issue_prefix or name.upper()[:5],
            budget_monthly_cents=budget_monthly_cents,
        )
    
    def get_or_create_project_company(
        self,
        project_name: str,
        project_path: str,
        budget_monthly_cents: int = 1000000,
    ) -> Company:
        """Convenience: ensure a company exists for a project."""
        return self.ensure_company(
            name=project_name,
            description=f"Auto-created for project at {project_path}",
            issue_prefix=project_name.upper().replace("-", "")[:10],
            budget_monthly_cents=budget_monthly_cents,
        )


# ==================== Global Instance ====================

_default_client: Optional[PaperclipClient] = None


def get_client(
    base_url: str = PAPERCLIP_DEFAULT_URL,
    timeout: int = PAPERCLIP_TIMEOUT,
) -> PaperclipClient:
    """Get or create the default Paperclip client (singleton)."""
    global _default_client
    if _default_client is None:
        _default_client = PaperclipClient(base_url=base_url, timeout=timeout)
    return _default_client


def set_client(client: PaperclipClient) -> None:
    """Set a custom default client."""
    global _default_client
    _default_client = client


# ==================== CLI Helper ====================

if __name__ == "__main__":
    import sys
    
    client = get_client()
    
    if len(sys.argv) < 2:
        print("Usage: python paperclip_client.py <command> [args...]")
        print("Commands: health, companies, create-company, budget, approvals")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "health":
        print(json.dumps(client.health_check(), indent=2))
    elif cmd == "companies":
        companies = client.list_companies()
        print(json.dumps([asdict(c) for c in companies], indent=2, ensure_ascii=False))
    elif cmd == "create-company":
        if len(sys.argv) < 3:
            print("Usage: create-company <name> [description]")
            sys.exit(1)
        name = sys.argv[2]
        desc = sys.argv[3] if len(sys.argv) > 3 else ""
        company = client.create_company(name, desc)
        print(json.dumps(asdict(company), indent=2, ensure_ascii=False))
    elif cmd == "budget":
        if len(sys.argv) < 3:
            print("Usage: budget <company_id>")
            sys.exit(1)
        budget = client.get_budget(sys.argv[2])
        print(json.dumps(asdict(budget), indent=2, ensure_ascii=False))
    elif cmd == "approvals":
        approvals = client.list_approvals()
        print(json.dumps([asdict(a) for a in approvals], indent=2, ensure_ascii=False))
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)