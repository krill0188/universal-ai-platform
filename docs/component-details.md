# Component Details

> Universal AI Engineering Platform - 각 컴포넌트 상세 명세

---

## 🔧 lib/paperclip_client.py

### 클래스: `PaperclipClient`

Paperclip Governance Server와의 모든 REST API 통신을 담당하는 클라이언트.

#### 초기화
```python
client = PaperclipClient(
    base_url="http://localhost:3001/api",
    timeout=30,
    api_key="optional"
)
```

#### 헬스체크
```python
health = client.health_check()
# {"status": "ok", "commit": "abc123..."}

ready = client.readiness_check()
# {"status": "ready"}

full = client.full_health()
# 전체 상태 정보 (버전, 배포모드, 인증상태, 기능플래그 등)
```

#### 세션 관리
```python
session = client.get_session()
# {"session": {"id": "...", "userId": "local-board"}, "user": {...}}
```

#### 조직(Companies) 관리
```python
# 목록 조회
companies = client.list_companies()
# [Company(id="...", name="MyProject", budget_monthly_cents=1000000, ...)]

# 단일 조회
company = client.get_company(company_id)

# 생성
company = client.create_company(
    name="MyProject",
    description="My AI Project",
    issue_prefix="MYP",
    budget_monthly_cents=1000000
)

# 수정
company = client.update_company(company_id, budget_monthly_cents=2000000)

# 삭제
client.delete_company(company_id)
```

#### 예산 관리
```python
# 예산 조회
budget = client.get_budget(company_id)
# BudgetInfo(monthly_cents=1000000, spent_cents=0, remaining_cents=1000000)

# 예산 설정
budget = client.set_budget(company_id, monthly_cents=2000000)

# 예산 승인 요청
approval = client.request_budget_approval(
    company_id=company_id,
    amount_cents=500000,
    title="Phase 2 Budget",
    description="Voice pipeline development"
)
```

#### 승인 게이트
```python
# 목록 조회
approvals = client.list_approvals(company_id, status="pending")

# 단일 조회
approval = client.get_approval(approval_id)

# 승인/거절
approval = client.decide_approval(
    approval_id=approval_id,
    decision="approve",  # or "reject"
    decided_by="local-board",
    reason="Approved for Phase 2"
)
```

#### 감사 로그
```python
entries = client.get_audit_log(
    company_id=company_id,
    actor_id="user-id",
    action="approval_created",
    limit=50,
    offset=0
)
```

#### 유틸리티
```python
# 조직 자동 생성/조회
company = client.ensure_company(
    name="MyProject",
    description="My AI Project",
    budget_monthly_cents=1000000
)

# 프로젝트용 조직 생성/조회
company = client.get_or_create_project_company(
    project_name="MyProject",
    project_path="/path/to/project",
    budget_monthly_cents=1000000
)
```

#### 데이터 클래스

```python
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

@dataclass
class BudgetInfo:
    company_id: str
    monthly_cents: int
    spent_cents: int
    remaining_cents: int
    currency: str = "KRW"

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
    decided_by: Optional[str]
    decided_at: Optional[str]
    decision_reason: Optional[str]
    payload: Dict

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
```

---

## 🌐 lib/platform_integrator.py

### 클래스: `PlatformIntegrator`

Paperclip ↔ Hermes ↔ Speckit ↔ Agora 통합 레이어.

#### 초기화
```python
integrator = PlatformIntegrator(paperclip_url="http://localhost:3001/api")
```

#### 플랫폼 검증
```python
health = integrator.verify_platform()
# {
#   "paperclip": {"healthy": True, "commit": "...", "session": "local-board"},
#   "companies_count": 3,
#   "platform_root": "/Users/amaster/.hermes",
#   "projects_root": "/Users/amaster/projectm"
# }
```

#### 프로젝트 부트스트랩
```python
ctx = integrator.bootstrap_project(
    project_name="MyProject",
    project_path="/path/to/project",
    description="My AI Project",
    budget_monthly_cents=2000000  # 20,000 KRW
)
```

**자동으로 수행되는 작업**:
1. Paperclip 조직 생성/조회
2. 프로젝트 디렉토리 구조 생성
3. Speckit 9프로필 설정 생성
4. Agora 8역할 팀 등록
5. Phase Control + 승인 게이트 설정
6. 라이브러리/스킬 복사
7. 컨텍스트 저장

#### 프로젝트 컨텍스트 조회
```python
ctx = integrator.get_project_context("MyProject")
# ProjectContext(company_id=..., project_name="MyProject", ...)

projects = integrator.list_projects()
# [ProjectContext(...), ...]
```

#### 예산 승인 요청
```python
approval = integrator.request_budget_approval(
    project_name="MyProject",
    amount_cents=500000,  # 5,000 KRW
    title="Phase 2 Budget",
    description="Voice pipeline development"
)
```

#### 승인 상태 확인
```python
status = integrator.check_approval_status("MyProject", approval_id)
```

#### 감사 추적
```python
audit = integrator.get_audit_trail("MyProject", limit=20)
```

#### 하트비트 (10분 주기 크론용)
```python
heartbeat = integrator.heartbeat("MyProject")
# {
#   "project": "MyProject",
#   "company_id": "...",
#   "timestamp": "2026-11-27T11:00:00Z",
#   "paperclip_healthy": true,
#   "pending_approvals": 0,
#   "budget_remaining_cents": 1000000,
#   "budget_spent_pct": 0.0
# }
```

#### 태스크 실행/상태
```python
# 태스크 실행 시작
exec = integrator.execute_task("MyProject", "T-01", "developer")

# 태스크 상태 조회
status = integrator.get_task_status("MyProject", "T-01")
# {"project": "MyProject", "task_id": "T-01", "status": "completed", ...}

# 전체 태스크 상태
all_status = integrator.get_task_status("MyProject", "")
```

---

## 🤖 lib/multi_bot_gateway.py

### 클래스: `MultiBotGateway`

5개 역할 봇(Researcher, Architect, Coder, Reviewer, Tester)에 이벤트 라우팅.

#### 초기화
```python
gateway = MultiBotGateway(config_path="/path/to/telegram_bots.yaml")
```

#### 이벤트 라우팅
```python
# 승인 요청 → Reviewer 봇
gateway.route_event("approval_request", {
    "title": "Phase 2 Budget",
    "amount": 800000
})

# 예산 알림 → Architect 봇
gateway.route_event("budget_alert", {"pct": 85, "remaining": 300000})

# Phase 전환 → Architect 봇
gateway.route_event("phase_transition", {
    "phase": 3,
    "name": "Non-GPS Fusion",
    "status": "completed"
})

# 연구 요청 → Researcher 봇
gateway.route_event("research_needed", {"topic": "Transformer for Drone Control"})

# 구현 요청 → Coder 봇
gateway.route_event("implementation", {
    "task": "T-41",
    "spec": "MPC/LUT/Geometric trajectory engine"
})

# 테스트 요청 → Tester 봇
gateway.route_event("test_request", {
    "phase": "Phase 4",
    "tests": ["MPC trajectory", "Deception patterns"]
})

# 코드 리뷰 → Reviewer 봇
gateway.route_event("code_review", {
    "pr": "T-42",
    "files": ["trajectory_engine.py"]
})

# 보안 감사 → Reviewer 봇
gateway.route_event("security_audit", {"target": "T-42 trajectory engine"})

# 배포 요청 → Architect 봇
gateway.route_event("deployment", {"env": "Jetson Orin", "version": "v1.2.0"})
```

#### 명령어 처리
```python
result = gateway.handle_command("coder", "user123", "/code", ["T-41 trajectory engine"])
# "💻 Coder: `/code T-41 trajectory engine` 실행 예정"
```

---

## 📱 lib/telegram_paperclip_gateway.py

### 클래스: `TelegramPaperclipGateway`

Paperclip 이벤트 모니터링 → Telegram DM 알림.

#### 초기화
```python
gateway = TelegramPaperclipGateway(
    bot_token="123456:ABC-DEF...",
    chat_id="382773750",
    paperclip_url="http://localhost:3001/api"
)
```

#### 모니터링 사이클
```python
results = gateway.run_monitoring_cycle(
    company_id="company-id",
    project_name="MyProject",
    phases={}
)
# {"approvals_notified": 2, "budget_alerts": 1, "phase_notifications": 0}
```

#### 개별 알림
```python
# 승인 알림
gateway.check_and_notify_approvals(company_id)

# 예산 알림
gateway.check_and_notify_budget(company_id)

# Phase 전환 알림
gateway.notify_phase_transition("MyProject", 3, "Non-GPS Fusion", "completed")
```

#### 메시지 포맷
```python
# 승인 알림
gate.format_approval_message(approval)
# "⏳ *승인 요청*\nPhase 2 예산 승인\n금액: 8,000 KRW\n[승인] [거절]"

# 예산 알림
gate.format_budget_alert(company_id, budget)
# "💰 *예산 알림*\n사용률: 85%\n잔여: 300,000 KRW"

# Phase 전환
gate.format_phase_transition("MyProject", 3, "Non-GPS", "completed")
# "🚀 *Phase Transition: MyProject*\nPhase 3 (Non-GPS 융합)\n상태: COMPLETED"
```

---

## ⚙️ scripts/bootstrap.py

### 클래스: `UniversalBootstrap`

#### 사용법
```bash
python bootstrap.py --project MyProject --path ~/projects/MyProject \
  --desc "My AI Project" --budget 20000
```

#### 내부 흐름
```python
def bootstrap(self):
    1. 프로젝트 디렉토리 구조 생성
    2. 템플릿 렌더링 (23개 파일)
    3. 라이브러리 복사 (4개 파일)
    4. 스킬 복사 (7개 스킬)
    5. Paperclip 조직 생성 (hermes paperclip onboard)
    6. Agora 팀 생성 (8개 역할)
    8. Speckit 초기화 (hermes speckit init)
    9. Phase Control 스킬 활성화
    9. Self-Learning 크론 등록 (6개)
    10. 라이브러리/스킬 프로젝트 로컬 복사
```

---

## 🔧 scripts/verify.py

### 검증 항목
```python
checks = [
    ("Paperclip Health", check_paperclip),
    ("Companies", check_companies),
    ("Telegram Bots", check_telegram_bots),
    ("Project Structure", check_project_structure),
    ("Crons", check_crons),
    ("Daemons", check_daemons),
]
```

### 사용법
```bash
python verify.py --project MyProject --path ~/projects/MyProject
```

---

## 🐳 docker-compose.yml

```yaml
services:
  paperclip:
    image: paperclipai/server:latest
    ports: ["3001:3001"]
    environment:
      - PORT=3001
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/paperclip
      - REDIS_URL=redis://redis:6379
    depends_on:
      db: {condition: service_healthy}
      redis: {condition: service_started}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3001/api/liveness"]
      interval: 30s
      timeout: 10s
      retries: 3

  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: paperclip
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    volumes: [postgres-data:/var/lib/postgresql/data]

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes: [redis-data:/data]
```

---

## 📋 Makefile 주요 타겟

```makefile
install          # 필수 도구 설치 (최초 1회)
bootstrap        # 프로젝트 부트스트랩 (메인)
up               # Paperclip + DB + Redis 시작
daemon-start     # Paperclip 게이트웨이 데몬 시작
setup-crons      # Self-Learning 크론 등록
verify           # 설치 검증
status           # 전체 상태 확인
logs             # Paperclip 로그 보기
daemon-logs      # 게이트웨이 데몬 로그
clean            # 전체 정리 (컨테이너 + 볼륨)
```