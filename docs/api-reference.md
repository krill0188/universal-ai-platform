# API Reference

> Universal AI Engineering Platform - API 레퍼런스

---

## 📡 Paperclip REST API

### Base URL
```
http://localhost:3001/api
```

### 인증
- 로컬 개발: 세션 기반 (쿠키)
- API 키: `Authorization: Bearer <token>` (향후 지원)

---

## 🏢 Companies (Organizations)

### 목록 조회
```
GET /api/companies
```
**Response**:
```json
[
  {
    "id": "uuid",
    "name": "MyProject",
    "description": "My AI Project",
    "status": "active",
    "issuePrefix": "MYP",
    "budgetMonthlyCents": 1000000,
    "spentMonthlyCents": 0,
    "defaultResponsibleUserId": "local-board",
    "requireBoardApprovalForNewAgents": false,
    "createdAt": "2026-11-27T10:00:00Z",
    "updatedAt": "2026-11-27T10:00:00Z"
  }
]
```

### 단일 조회
```
GET /api/companies/:id
```

### 생성
```
POST /api/companies
Content-Type: application/json

{
  "name": "MyProject",
  "description": "My AI Project",
  "issuePrefix": "MYP",
  "budgetMonthlyCents": 1000000,
  "requireBoardApprovalForNewAgents": false
}
```

### 수정
```
PATCH /api/companies/:id
Content-Type: application/json

{
  "name": "New Name",
  "budgetMonthlyCents": 2000000
}
```

### 삭제
```
DELETE /api/companies/:id
```

---

## 💰 Budget (Costs)

### 요약 조회
```
GET /api/companies/:companyId/costs/summary
```
**Response**:
```json
{
  "companyId": "uuid",
  "monthlyCents": 1000000,
  "spentCents": 150000,
  "remainingCents": 850000,
  "currency": "KRW"
}
```

### 예산 설정 (구독)
```
POST /api/companies/:companyId/costs/subscriptions
Content-Type: application/json

{
  "monthlyCents": 2000000,
  "currency": "KRW"
}
```

### 지출 이벤트 기록
```
POST /api/companies/:companyId/cost-events
Content-Type: application/json

{
  "amountCents": 50000,
  "currency": "KRW",
  "description": "GPU training",
  "kind": "compute"
}
```

---

## ✅ Approvals (승인 게이트)

### 목록 조회
```
GET /api/companies/:companyId/approvals?status=pending
```

**Response**:
```json
[
  {
    "id": "uuid",
    "companyId": "uuid",
    "type": "budget_override_required",
    "title": "Phase 2 Budget",
    "description": "Voice pipeline development",
    "status": "pending",
    "payload": {"amountCents": 800000, "currency": "KRW"},
    "requestedByUserId": "local-board",
    "createdAt": "2026-11-27T10:00:00Z",
    "decidedByUserId": null,
    "decidedAt": null,
    "decisionNote": null
  }
]
```

### 단일 조회
```
GET /api/approvals/:id
```

### 승인
```
POST /api/approvals/:id/approve
Content-Type: application/json

{
  "decisionNote": "Approved for Phase 2"
}
```

### 거절
```
POST /api/approvals/:id/reject
Content-Type: application/json

{
  "decisionNote": "Budget exceeded"
}
```

### 수정 요청
```
POST /api/approvals/:id/request-revision
Content-Type: application/json

{
  "decisionNote": "Need more details"
}
```

### 재제출
```
POST /api/approvals/:id/resubmit
Content-Type: application/json

{
  "payload": {"amountCents": 500000}
}
```

---

## 📋 Audit (감사 로그)

### 조회
```
GET /api/audit?companyId=uuid&actorId=user-id&action=approval_created&limit=50&offset=0
```

**Response**:
```json
[
  {
    "id": "uuid",
    "companyId": "uuid",
    "actorId": "local-board",
    "action": "approval_created",
    "resourceType": "approval",
    "resourceId": "uuid",
    "metadata": {"amount": 800000},
    "timestamp": "2026-11-27T10:00:00Z"
  }
]
```

---

## 🏥 Health & Status

### Liveness (헬스체크)
```
GET /api/liveness
```
**Response**:
```json
{"status": "ok", "commit": "abc123..."}
```

### Readiness (레디니스)
```
GET /api/ready
```
**Response**:
```json
{"status": "ready"}
```

### 전체 상태
```
GET /api/health
```
**Response**:
```json
{
  "status": "ok",
  "version": "2026.1117.0",
  "serverVersion": "2026.1117.0",
  "commit": "abc123...",
  "deploymentMode": "local_trusted",
  "deploymentExposure": "private",
  "localAiLoginSupported": true,
  "authReady": true,
  "bootstrapStatus": "ready",
  "bootstrapInviteActive": false,
  "features": {"companyDeletionEnabled": true},
  "serverInfo": {...},
  "startupRecovery": {"phase": "ready"},
  "databaseBackup": {"enabled": true, "status": "ok"},
  "warnings": []
}
```

### 세션 확인
```
GET /api/auth/get-session
```
**Response**:
```json
{
  "session": {
    "id": "paperclip:local_implicit:local-board",
    "userId": "local-board"
  },
  "user": {
    "id": "local-board",
    "email": "local@paperclip.local",
    "name": "Board"
  },
  "sentryDsn": null,
  "sentryEnvironment": null
}
```

---

## 🤖 Telegram Bot API (Multi-Bot Gateway)

### 이벤트 전송 (Python)
```python
from multi_bot_gateway import MultiBotGateway

gateway = MultiBotGateway()

# 승인 요청
gateway.route_event("approval_request", {
    "title": "Phase 2 Budget",
    "amount": 800000
})

# 구현 요청
gateway.route_event("implementation", {
    "task": "T-41",
    "spec": "MPC/LUT/Geometric trajectory engine"
})
```

### 지원 이벤트 타입

| 이벤트 타입 | 대상 봇 | 페이로드 예시 |
|------------|---------|---------------|
| `approval_request` | Reviewer | `{"title": "...", "amount": 500000}` |
| `budget_alert` | Architect | `{"pct": 85, "remaining": 300000}` |
| `phase_transition` | Architect | `{"phase": 3, "name": "Non-GPS", "status": "completed"}` |
| `research_needed` | Researcher | `{"topic": "Transformer for Drone"}` |
| `implementation` | Coder | `{"task": "T-41", "spec": "..."}` |
| `test_request` | Tester | `{"phase": "4", "tests": ["a", "b"]}` |
| `code_review` | Reviewer | `{"pr": "T-42", "files": ["file.py"]}` |
| `security_audit` | Reviewer | `{"target": "T-42"}` |
| `deployment` | Architect | `{"env": "Jetson", "version": "v1.2"}` |

---

## 📱 Telegram Bot Commands

각 봇별 지원 명령어:

### Researcher (@agent_resear_BOT)
```
/search <query>          # 웹 검색
/paper <arxiv_id>        # 논문 조회
/summarize <url>         # URL 요약
/trend <topic>           # 트렌드 분석
```

### Architect (@agent_archi_bot)
```
/design <requirement>    # 설계 요청
/review <spec>           # 명세 검토
/diagram <type>          # 다이어그램 생성
/adr <title>             # ADR 생성
```

### Coder (@agent_coders_BOT)
```
/code <spec>             # 코드 생성
/review <pr_url>         # PR 리뷰
/fix <error>             # 에러 수정
/refactor <file>         # 리팩토링
```

### Reviewer (@agent_reviewe_BOT)
```
/review <pr_url>         # 코드 리뷰
/security <file>         # 보안 스캔
/approve <pr_id>         # 승인
/reject <pr_id> <reason> # 거절
```

### Tester (@agent_testers_BOT)
```
/test <spec>             # 테스트 생성
/coverage <project>      # 커버리지 확인
/e2e <scenario>          # E2E 테스트
/bench <target>          # 벤치마크
```

---

## ⚙️ Phase Control CLI

```bash
# Phase 상태 확인
python phase_control.py <project> check <phase>

# 승인 요청
python phase_control.py <project> request-approval <current_phase>

# 전체 상태
python phase_control.py <project> status
```

**출력 예시**:
```
Phase 1 (기반 인프라): 10/10 (100.0%)
Phase 2 (음성인식): 10/10 (100.0%)
Phase 3 (Non-GPS): 10/10 (100.0%)
Phase 4 (다이브): 7/7 (100.0%)
Phase 5 (기만): 13/13 (100.0%)
Phase 6 (위험/안전): 12/12 (100.0%)
Phase 7 (통합): 21/21 (100.0%)
Phase 8 (충돌회피): 6/6 (100.0%)
```

---

## 📊 Self-Learning Skills CLI

### Background Reviewer
```bash
python -m background_reviewer --project MyProject --iter 10
```

### Vector Knowledge
```bash
python -m vector_knowledge --project MyProject --incremental
```

### Experience Replay
```bash
python -m experience_replay --max-age 30
```

### Prompt Optimizer
```bash
python -m prompt_optimizer --generations 5
```

### Learning Loop
```bash
python -m learning_loop --target MyProject --source-projects all
```

### Skill Workshop
```bash
python -m skill_workshop --sync --validate
```

### Fine-Tuner
```bash
python -m fine_tuner --model nemotron-3-ultra --method lora --epochs 3
```

---

## 🔧 Phase Control API (platform_integrator.py)

### ProjectContext
```python
@dataclass
class ProjectContext:
    company_id: str
    company_name: str
    project_name: str
    project_path: Path
    speckit_profiles: List[str]
    agora_roles: List[str]
    budget_cents: int
    metadata: Dict
    created_at: str
```

### 주요 메서드

| 메서드 | 설명 |
|--------|------|
| `verify_platform()` | 플랫폼 전체 상태 검증 |
| `bootstrap_project()` | 새 프로젝트 부트스트랩 |
| `get_project_context(name)` | 프로젝트 컨텍스트 로드 |
| `list_projects()` | 등록된 프로젝트 목록 |
| `request_budget_approval()` | 예산 승인 요청 |
| `check_approval_status()` | 승인 상태 확인 |
| `get_audit_trail()` | 감사 로그 조회 |
| `heartbeat(project)` | 하트비트 (크론용) |
| `execute_task(project, task_id, role)` | 태스크 실행 시작 |
| `get_task_status(project, task_id)` | 태스크 상태 조회 |

---

## 📱 Telegram Bot API (직접 호출)

### 메시지 전송
```bash
curl -X POST "https://api.telegram.org/bot<TOKEN>/sendMessage" \
  -H "Content-Type: application/json" \
  -d '{"chat_id": "382773750", "text": "Hello", "parse_mode": "Markdown"}'
```

### 봇 정보 조회
```bash
curl "https://api.telegram.org/bot<TOKEN>/getMe"
```

### 웹훅 설정 (선택사항)
```bash
curl -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://your-domain.com/webhook"}'
```

---

## 🐳 Docker API

### 컨테이너 관리
```bash
# 시작
docker-compose up -d

# 중지
docker-compose down

# 로그
docker-compose logs -f paperclip

# 상태
docker-compose ps

# 재빌드
docker-compose build --no-cache
```

### 헬스체크
```bash
curl http://localhost:3001/api/liveness
curl http://localhost:3001/api/ready
```

---

## 📋 에러 코드

| HTTP 코드 | 의미 | 해결 |
|----------|------|------|
| 400 | Bad Request | 요청 파라미터 확인 |
| 401 | Unauthorized | 인증 토큰 확인 |
| 403 | Forbidden | 권한 없음 |
| 404 | Not Found | 리소스 없음 |
| 409 | Conflict | 중복 리소스 |
| 422 | Unprocessable | 유효성 검사 실패 |
| 429 | Too Many Requests | 속도 제한 |
| 500 | Server Error | 서버 로그 확인 |
| 503 | Service Unavailable | 서비스 점검 중 |

---

## 🔗 유용한 링크

- [Paperclip GitHub](https://github.com/paperclip-ai/paperclip)
- [Hermes Agent Docs](https://hermes-agent.ai/docs)
- [OpenRouter Models](https://openrouter.ai/models)
- [NVIDIA NIM](https://build.nvidia.com)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [SpecKit](https://github.com/speckit/speckit)
- [Agora](https://github.com/agora/agora)