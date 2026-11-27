# Architecture Overview

> Universal AI Engineering Platform - 시스템 아키텍처 상세 문서

---

## 🏗️ 전체 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        UNIVERSAL AI PLATFORM LAYER                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐  │
│  │ Paperclip        │  │ Hermes Runtime   │  │ Self-Learning Pipeline   │  │
│  │ Governance       │  │ + Model Chain    │  │ (6 Skills)               │  │
│  │ (Port 3001)      │  │ (NIM 3 + OR 3)   │  │                          │  │
│  │                  │  │                  │  │ • Skill Workshop         │  │
│  │ • Organizations  │  │ • 20 Free Models │  │ • Background Reviewer    │  │
│  │ • Budget & Gates │  │ • Fallback Chain │  │ • Prompt Optimizer       │  │
│  │ • Audit Logs     │  │ • Role Routing   │  │ • Vector Knowledge       │  │
│  │ • Permissions    │  │                  │  │ • Experience Replay      │  │
│  │ • REST API       │  │                  │  │ • Learning Loop          │  │
│  └────────┬─────────┘  └────────┬─────────┘  │ • Fine-Tuner (LoRA)      │  │
│           │                     │            └──────────────────────────┘  │
│           │                     │                     │                    │
│           └─────────────────────┼─────────────────────┘                    │
│                                 ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────┐     │
│  │              Agora 8-Role Team + Speckit 9-Profile System        │     │
│  │                                                                   │     │
│  │  Agora Roles:     leader, architect, developer, reviewer,        │     │
│  │                   tester, devops, researcher, writer             │     │
│  │  Speckit Profiles: orchestrator, planner, researcher, architect, │     │
│  │                    coder, reviewer, tester, docwriter,           │     │
│  │                    memorykeeper                                  │     │
│  │  Workflow: SpecKit 7-stage (Clarify→Analyze→Plan→Spec→           │     │
│  │            Tasks→Execute→Verify) + Phase Control + Approval Gates │     │
│  └──────────────────────────────────────────────────────────────────┘     │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
             ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
             │  Project A  │ │  Project B  │ │  Project C  │
             │ (Q250-V3)   │ │ (Drone Wiki)│ │ (New Proj)  │
             └─────────────┘ └─────────────┘ └─────────────┘
```

---

## 🔧 핵심 컴포넌트 상세

### 1. Paperclip Governance Server (Port 3001)

**역할**: 중앙 거버넌스 - 조직/예산/승인/감사로그/권한 관리

**기술 스택**:
- Node.js/TypeScript (Paperclip AI 서버)
- PostgreSQL (임베디드 또는 외부)
- Redis (캐시/세션)
- REST API + WebSocket

**API 엔드포인트**:
```
GET    /api/liveness          # 헬스체크
GET    /api/ready             # 레디니스
GET    /api/health            # 전체 상태
GET    /api/auth/get-session  # 현재 세션
GET    /api/companies         # 조직 목록
POST   /api/companies         # 조직 생성
GET    /api/companies/:id     # 조직 상세
PATCH  /api/companies/:id     # 조직 수정
DELETE /api/companies/:id     # 조직 삭제
GET    /api/companies/:id/costs/summary     # 예산 요약
POST   /api/companies/:id/costs/subscriptions  # 예산 설정
GET    /api/companies/:id/approvals         # 승인 게이트 목록
POST   /api/companies/:id/approvals         # 승인 요청
GET    /api/approvals/:id                   # 승인 상세
POST   /api/approvals/:id/approve           # 승인
POST   /api/approvals/:id/reject            # 거절
GET    /api/audit                           # 감사 로그
```

**데이터 모델**:
```typescript
interface Company {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'paused';
  issuePrefix: string;        // 예: "Q25"
  budgetMonthlyCents: number; // 월 예산 (센트)
  spentMonthlyCents: number;  // 당월 지출
  defaultResponsibleUserId: string;
  requireBoardApprovalForNewAgents: boolean;
  createdAt: string;
  updatedAt: string;
}

interface ApprovalGate {
  id: string;
  companyId: string;
  type: 'budget_override_required' | 'hire_agent' | 'approve_ceo_strategy' | 'request_board_approval';
  title: string;
  description: string;
  status: 'pending' | 'revision_requested' | 'approved' | 'rejected' | 'cancelled';
  payload: Record<string, unknown>;
  requestedByUserId: string;
  requestedAt: string;
  decidedByUserId?: string;
  decidedAt?: string;
  decisionNote?: string;
}
```

---

### 2. Hermes Runtime + Model Fallback Chain

**역할**: LLM 추론 런타임 + 20개 모델 자동 폴백

**폴백 체인 구조 (20개 모델)**:

```mermaid
graph TD
    A[Request] --> B{Tier 1: NIM 3keys}
    B -->|Success| C[Response]
    B -->|Fail| D{Tier 2: OpenRouter 15 Free}
    D -->|Success| C
    D -->|Fail| E{Tier 3: NIM Additional}
    E -->|Success| C
    E -->|Fail| F[Error: All Exhausted]
```

**모델 상세 (20개)**:

| Tier | Provider | Model | Keys | 용도 |
|------|----------|-------|------|------|
| 1 | NVIDIA NIM | nemotron-3-ultra-550b-a55b | 3 | Primary |
| 2 | OpenRouter | nemotron-3-ultra-550b-a55b:free | 3 | Fallback 1 |
| 2 | OpenRouter | inkling-small:free | 1 | Coder |
| 2 | OpenRouter | qwen3.8-27b:free | 1 | Researcher |
| 2 | OpenRouter | gemma-4-31b-it:free | 1 | Architect |
| 2 | OpenRouter | nemotron-3-super-120b:free | 1 | Heavy |
| 2 | OpenRouter | nemotron-3.5-lightning:free | 1 | Fast |
| 2 | OpenRouter | laguna-s-2.1:free | 1 | Code |
| 2 | OpenRouter | nemotron-3-nano-omni:free | 1 | Multi-modal |
| 2 | OpenRouter | gemma-4-26b:free | 1 | Balanced |
| 2 | OpenRouter | openrouter/free (catch-all) | 1 | Last resort |
| 3 | NVIDIA NIM | nemotron-3-super-120b-a12b | 1 | Heavy |
| 3 | NVIDIA NIM | nemotron-3.5-super-vl-120b | 1 | Vision |
| 3 | NVIDIA NIM | nemotron-3.5-lightning-30b | 1 | Fast |
| 3 | NVIDIA NIM | nemotron-3.5-embed-8b | 1 | Embedding |
| 3 | NVIDIA NIM | nemotron-3.5-rerank-8b | 1 | Reranking |

**역할별 라우팅**:

| 역할 | Primary Model | Fallback Chain |
|------|---------------|----------------|
| Coder | inkling-small:free | qwen3.8-27b → nemotron-3-ultra |
| Architect | gemma-4-31b-it:free | nemotron-3-ultra → inkling-small |
| Researcher | qwen3.8-27b:free | gemma-4-31b → nemotron-3-ultra |
| Orchestrator | nemotron-3-ultra:free | gemma-4-31b → inkling-small |
| Planner | gemma-4-31b-it:free | nemotron-3-ultra → qwen3.8-27b |
| Reviewer | inkling-small:free | qwen3.8-27b → nemotron-3-ultra |
| Tester | inkling-small:free | gemma-4-31b → nemotron-3-ultra |
| Docwriter | inkling-small:free | qwen3.8-27b → nemotron-3-ultra |
| Memorykeeper | nemotron-3.5-embed-8b | nemotron-3.5-rerank-8b |

---

### 3. Agora 8-Role Team

**역할**: 자율 실행 팀 - 각 역할별 전문 에이전트

| 역할 | 모델 | 주요 책임 | 권한 |
|------|------|-----------|------|
| **Leader** | orchestrator | 태스크 분배, 진행 모니터링, 에스컬레이션 | 위임, 승인, 모니터링, 에스컬레이션 |
| **Architect** | architect | 시스템 설계, 아키텍처 결정, ADR 작성 | 설계, 다이어그램, ADR, 승인 |
| **Developer** | coder | 구현, 리팩토링, 디버깅, 테스트 작성 | 코드 생성, 리뷰, 수정, 테스트 |
| **Reviewer** | reviewer | 코드 리뷰, 보안 스캔, 품질 보증 | 리뷰, 보안 스캔, 승인/거절 |
| **Tester** | tester | 테스트 생성, 실행, 커버리지, 벤치마크 | 테스트 생성, 실행, 커버리지 |
| **DevOps** | devops | 배포, 인프라, 모니터링, CI/CD | 배포, 인프라, 롤백 |
| **Researcher** | researcher | 기술 조사, 논문 분석, 트렌드 분석 | 검색, 요약, 트렌드 분석 |
| **Writer** | docwriter | 문서화, 가이드 작성, 지식 베이스 | 문서 생성, 가이드, 번역 |

**워커 설정 예시**:
```json
{
  "name": "MyProject-architect",
  "role": "architect",
  "model": "architect",
  "profile_dir": "~/.hermes/profiles/MyProject-architect",
  "chat_id": "382773750",
  "permissions": ["design", "review", "approve", "diagram", "adr"]
}
```

---

### 4. Speckit 9-Profile System

**역할**: SpecKit 7단계 워크플로 + 역할별 모델 라우팅

**9개 프로필**:
| 프로필 | 역할 | Primary Model | Fallback |
|--------|------|---------------|----------|
| Orchestrator | 전체 조정 | nemotron-3-ultra:free | gemma-4-31b |
| Planner | 기획/분해 | gemma-4-31b-it:free | nemotron-3-ultra |
| Researcher | 조사/분석 | qwen3.8-27b:free | gemma-4-31b |
| Architect | 설계/결정 | gemma-4-31b-it:free | nemotron-3-ultra |
| Coder | 구현 | inkling-small:free | qwen3.8-27b |
| Reviewer | 리뷰/승인 | inkling-small:free | qwen3.8-27b |
| Tester | 테스트 | inkling-small:free | gemma-4-31b |
| Docwriter | 문서화 | inkling-small:free | qwen3.8-27b |
| Memorykeeper | 지식 관리 | nemotron-3.5-embed-8b | nemotron-3.5-rerank-8b |

**SpecKit 7단계 워크플로**:
```
1. Clarify (명확화)     → 요구사항 명확화, 질문 생성
2. Analyze (분석)       → 기술적 분석, 리스크 평가
3. Plan (계획)          → 작업 분해, 의존성 파악
4. Spec (명세)          → 기술 명세서 작성
5. Tasks (작업 분해)    → 실행 가능한 태스크 분해
6. Execute (실행)       → 실제 구현/테스트/리뷰
7. Verify (검증)        → DoD 검증, 승인 게이트
```

---

### 5. Self-Learning Pipeline (7 Skills)

| 스킬 | 기능 | 주기 | 기술 |
|------|------|------|------|
| **Skill Workshop** | 스킬 CRUD + 버전관리 | 상시 | OpenClaw 패턴 |
| **Background Reviewer** | 10 iter/24h 자동 리뷰 | 6시간 | 주기적 실행 |
| **Prompt Optimizer** | DSPy BootstrapFewShot + 진화 | 주 1회 | DSPy + 진화적 알고리즘 |
| **Vector Knowledge** | FAISS + NIM embed-8b 인덱싱 | 매일 3시 | FAISS + NIM embed-8b |
| **Experience Replay** | SumTree α/β 우선순위 리플레이 | 주 1회 | Prioritized Replay |
| **Learning Loop** | 교차 에이전트 지식 전이 | 매일 1시 | Agent-to-Agent Transfer |
| **Fine-Tuner** | LoRA/QLoRA 시뮬레이션 | 수동 | PEFT + TRL |

---

### 6. Phase Control + Approval Gates

**상태 머신**:
```
Phase 1 (기반 인프라) → [승인 게이트] → Phase 2 (음성인식)
      ↓                                    ↓
  T-01~T-10                          T-11~T-20
      ↓                                    ↓
[승인 게이트: 5,000 KRW]           [승인 게이트: 8,000 KRW]
      ↓                                    ↓
Phase 3 (Non-GPS)                    Phase 4 (다이브)
      ↓                                    ↓
  T-21~T-30                          T-41~T-47
      ↓                                    ↓
[승인 게이트: 10,000 KRW]          [승인 게이트: 8,000 KRW]
      ↓                                    ↓
Phase 5 (기만 엔진)                  Phase 6 (위험/안전)
      ↓                                    ↓
  T-61~T-73                          T-74~T-85
      ↓                                    ↓
[승인 게이트: 10,000 KRW]          [승인 게이트: 8,000 KRW]
      ↓                                    ↓
Phase 7 (통합/검증)                  Phase 8 (충돌회피)
      ↓                                    ↓
  T-86~T-106                         T-81~T-86
      ↓                                    ↓
[승인 게이트: 15,000 KRW]          [승인 게이트: 10,000 KRW]
```

**승인 게이트 플로우**:
```
Phase 완료
    ↓
phase_control.py check → is_complete: true
    ↓
phase_control.py request-approval (다음 Phase)
    ↓
Paperclip에 approval gate 생성 (budget_override_required)
    ↓
Telegram DM으로 승인 요청 알림 (Reviewer 봇)
    ↓
사용자 /approve 또는 /reject
    ↓
Paperclip에서 승인/거절 처리
    ↓
다음 Phase 자동 시작 또는 차단
```

---

### 7. Telegram 1:1 DM Alert System

**구성**:
- **Alert Bot**: Paperclip 게이트웨이 모니터링 → 승인/예산/Phase 알림
- **5개 역할 봇**: 이벤트 라우팅 → 해당 역할 봇이 DM 전송

**이벤트 라우팅 테이블**:
| 이벤트 타입 | 대상 봇 | 설명 |
|------------|---------|------|
| `phase_transition` | Architect | Phase 전환 완료/시작 |
| `approval_request` | Reviewer | 승인 게이트 요청 |
| `budget_alert` | Architect | 예산 임계값 초과 |
| `research_needed` | Researcher | 조사 요청 |
| `implementation` | Coder | 구현 요청 |
| `test_request` | Tester | 테스트 요청 |
| `code_review` | Reviewer | 코드 리뷰 요청 |
| `security_audit` | Reviewer | 보안 감사 |
| `deployment` | Architect | 배포 요청 |

**메시지 포맷 예시**:
```
🚀 *Phase Transition: MyProject*
*Phase:* 3 (Non-GPS 융합)
*Status:* COMPLETED
*Time:* 2026-11-27T11:30:00Z

⏳ *승인 요청: Phase 4 예산 승인*
*금액:* 8,000 KRW
*사유:* Phase 4 다이브 어택 시스템 진입
[승인] [거절] 버튼
```

---

## 📊 데이터 플로우

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   User      │────▶│  Hermes     │────▶│  Paperclip  │
│   Request   │     │  Runtime    │     │  Governance │
└─────────────┘     └──────┬──────┘     └──────┬──────┘
                           │                   │
                           ▼                   ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Agora     │     │  Approval   │
                    │   Team      │     │   Gates     │
                    └──────┬──────┘     └──────┬──────┘
                           │                   │
                           ▼                   ▼
                    ┌─────────────────────────────┐
                    │      Telegram DM Alert      │
                    │  (Multi-Bot Gateway Route)  │
                    └─────────────────────────────┘
```

---

## 🔐 보안 고려사항

1. **시크릿 관리**: 모든 키/토큰은 `.env` 파일에만 저장, Git 추적 제외
2. **권한 분리**: 역할별 봇 권한 최소화 (최소 권한 원칙)
3. **감사 로그**: 모든 승인/거절/변경 작업 Paperclip에 기록
4. **네트워크 격리**: Docker 네트워크로 서비스 간 격리
5. **비밀번호 정책**: PostgreSQL/Redis 기본 비밀번호 변경 필수

---

## 📈 확장성 고려사항

| 영역 | 현재 | 확장 방향 |
|------|------|-----------|
| 모델 | 20개 | 로컬 LLM (Ollama/vLLM) 추가 |
| 프로젝트 | 단일/다중 | 멀티테넌시 지원 |
| 알림 | Telegram | Slack/Discord/Email 추가 |
| 스토리지 | 로컬/PostgreSQL | S3/MinIO + 벡터 DB |
| 컴퓨트 | 로컬/Docker | Kubernetes/K8s 오케스트레이션 |