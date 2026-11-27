# File Tree

> Universal AI Engineering Platform - 전체 파일 트리 구조

---

## 📁 전체 레포지토리 구조

```
universal-ai-platform/
├── .github/
│   ├── workflows/
│   │   └── ci.yml                    # CI/CD 파이프라인
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── config_help.md
│   └── dependabot.yml                # 의존성 자동 업데이트
├── .gitignore                        # 시크릿/빌드 산출물 제외
├── .env.template                     # 환경변수 템플릿 (복사 후 수정)
├── docker-compose.yml                # Paperclip + PostgreSQL + Redis
├── docker-compose.override.yml.example  # 로컬 오버라이드 예시
├── Makefile                          # 편의 명령어
├── README.md                         # 메인 문서
├── ARCHITECTURE.md                   # 시스템 아키텍처 상세
├── INSTALL.md                        # 설치 가이드
├── CONFIG.md                         # 설정 가이드
├── TROUBLESHOOTING.md                # 문제해결
├── CONTRIBUTING.md                   # 기여 가이드
├── LICENSE                           # MIT License
├── scripts/
│   ├── bootstrap.py                  # 메인 부트스트랩 (Jinja2 템플릿)
│   ├── setup_crons.sh                # Self-Learning 크론 등록
│   ├── start_daemons.sh              # 데몬 실행
│   ├── stop_daemons.sh               # 데몬 중지
│   ├── verify.py                     # 설치 검증
│   └── paperclip_onboard.sh          # Paperclip 온보딩
├── lib/                              # 공통 라이브러리 (템플릿 아님, 그대로 사용)
│   ├── __init__.py
│   ├── paperclip_client.py
│   ├── platform_integrator.py
│   ├── multi_bot_gateway.py
│   └── telegram_paperclip_gateway.py
├── templates/                        # Jinja2 템플릿 (핵심!)
│   ├── hermes/
│   │   ├── config.yaml.j2
│   │   └── telegram_bots.yaml.j2
│   ├── project/
│   │   ├── .hermes/governance/
│   │   │   ├── telegram_bots.yaml.j2
│   │   │   ├── multi_bot_gateway.py
│   │   │   ├── telegram_paperclip_gateway.py
│   │   │   ├── phase_control.py
│   │   │   ├── paperclip_client.py
│   │   │   ├── platform_integrator.py
│   │   │   └── config.json.j2
│   │   ├── .speckit/
│   │   │   ├── llm_providers.yaml.j2
│   │   │   └── routing_rules.yaml.j2
│   │   ├── .agora/
│   │   │   ├── team.json.j2
│   │   │   └── workers/
│   │   │       ├── leader.json.j2
│   │   │       ├── architect.json.j2
│   │   │       ├── developer.json.j2
│   │   │       ├── reviewer.json.j2
│   │   │       ├── tester.json.j2
│   │   │       ├── devops.json.j2
│   │   │       ├── researcher.json.j2
│   │   │       └── writer.json.j2
│   │   ├── .speckit/
│   │   │   ├── llm_providers.yaml.j2
│   │   │   └── routing_rules.yaml.j2
│   │   ├── .speckit/profiles/
│   │   │   ├── coder/llm_providers.yaml.j2
│   │   │   ├── architect/llm_providers.yaml.j2
│   │   │   ├── researcher/llm_providers.yaml.j2
│   │   │   ├── reviewer/llm_providers.yaml.j2
│   │   │   ├── tester/llm_providers.yaml.j2
│   │   │   ├── orchestrator/llm_providers.yaml.j2
│   │   │   ├── planner/llm_providers.yaml.j2
│   │   │   ├── docwriter/llm_providers.yaml.j2
│   │   │   └── memorykeeper/llm_providers.yaml.j2
│   │   ├── .specs/tasks.md.j2
│   │   ├── SOUL.md.j2
│   │   └── .hermes/governance/config.json.j2
│   └── hermes/
│       ├── config.yaml.j2
│       └── telegram_bots.yaml.j2
├── skills/                           # 스킬 디렉토리 (그대로 복사)
│   ├── self-learning/
│   │   ├── background-reviewer/
│   │   ├── vector-knowledge/
│   │   ├── experience-replay/
│   │   ├── prompt-optimizer/
│   │   ├── learning-loop/
│   │   ├── skill-workshop/
│   │   └── fine-tuner/
│   ├── phase-control/
│   ├── speckit-workflow/
│   └── paperclip-server-operation/
├── docker/
│   ├── Dockerfile.paperclip          # Paperclip 커스텀 이미지
│   └── Dockerfile.hermes             # Hermes 런타임 (선택)
├── tests/
│   ├── test_bootstrap.py
│   ├── test_paperclip.py
│   ├── test_telegram.py
│   └── test_multi_bot.py
└── docs/
    ├── architecture-overview.md
    ├── file-tree.md
    ├── component-details.md
    └── api-reference.md
```

---

## 📂 주요 디렉토리 설명

### `/scripts/` - 실행 스크립트
| 파일 | 용도 |
|------|------|
| `bootstrap.py` | 메인 부트스트랩 (Jinja2 템플릿 렌더링 + 프로젝트 생성) |
| `setup_crons.sh` | Self-Learning 크론 등록 |
| `start_daemons.sh` | Paperclip + 데몬 시작 |
| `stop_daemons.sh` | 데몬 중지 |
| `verify.py` | 설치 검증 |
| `paperclip_onboard.sh` | Paperclip 온보딩 자동화 |

### `/lib/` - 공통 라이브러리 (템플릿 아님, 그대로 복사)
| 파일 | 용도 |
|------|------|
| `paperclip_client.py` | Paperclip REST 클라이언트 |
| `platform_integrator.py` | 프로젝트 부트스트랩 + Agora/Speckit 연동 |
| `multi_bot_gateway.py` | 5개 역할 봇 이벤트 라우팅 |
| `telegram_paperclip_gateway.py` | Paperclip 모니터링 데몬 |

### `/templates/` - Jinja2 템플릿 (핵심!)
자동으로 렌더링되어 프로젝트에 복사되는 템플릿들

| 템플릿 | 렌더링 대상 | 설명 |
|--------|-------------|------|
| `hermes/config.yaml.j2` | `~/.hermes/config.yaml` | Hermes 20모델 폴백체인 |
| `hermes/telegram_bots.yaml.j2` | `~/.hermes/telegram_bots.yaml` | 5개 역할 봇 설정 |
| `project/.hermes/governance/*.j2` | 프로젝트/.hermes/governance/ | 프로젝트 거버넌스 설정 |
| `project/.speckit/*.j2` | 프로젝트/.speckit/ | Speckit 9프로필 설정 |
| `project/.agora/*.j2` | 프로젝트/.agora/ | Agora 8역할 팀 설정 |
| `project/.specs/tasks.md.j2` | `.specs/tasks.md` | SpecKit 태스크 템플릿 |
| `project/SOUL.md.j2` | `SOUL.md` | 프로젝트 헌장 |
| `project/.hermes/governance/config.json.j2` | `.hermes/governance/config.json` | Paperclip 연동 설정 |

### `/skills/` - Self-Learning 스킬 (그대로 복사)
| 스킬 | 기능 |
|------|------|
| `background-reviewer/` | 10 iter/24h 자동 리뷰 |
| `vector-knowledge/` | FAISS + NIM embed-8b 인덱싱 |
| `experience-replay/` | SumTree α/β 우선순위 리플레이 |
| `prompt-optimizer/` | DSPy BootstrapFewShot + 진화 |
| `learning-loop/` | 교차 에이전트 지식 전송 |
| `skill-workshop/` | 스킬 CRUD + 버전관리 |
| `fine-tuner/` | LoRA/QLoRA 시뮬레이션 |

### `/docker/` - Docker 설정
| 파일 | 용도 |
|------|------|
| `Dockerfile.paperclip` | Paperclip 커스텀 이미지 |
| `Dockerfile.hermes` | Hermes 런타임 (선택) |

### `/tests/` - 테스트 코드
| 파일 | 용도 |
|------|------|
| `test_bootstrap.py` | 부트스트랩 테스트 |
| `test_paperclip.py` | Paperclip 연동 테스트 |
| `test_telegram.py` | Telegram 봇 테스트 |
| `test_multi_bot.py` | 멀티봇 게이트웨이 테스트 |

### `/docs/` - 문서
| 파일 | 설명 |
|------|------|
| `architecture-overview.md` | 시스템 아키텍처 상세 |
| `file-tree.md` | 이 문서 |
| `component-details.md` | 컴포넌트 상세 |
| `api-reference.md` | API 레퍼런스 |

### 프로젝트 생성 후 구조 (`~/projects/MyProject/`)

```
MyProject/
├── .hermes/
│   ├── config.yaml              # Hermes 20모델 폴백체인
│   ├── telegram_bots.yaml       # 5개 역할 봇 설정
│   └── governance/              # 프로젝트 거버넌스
│       ├── multi_bot_gateway.py    # 이벤트 라우팅 (9개 타입)
│       ├── telegram_paperclip_gateway.py  # Paperclip 모니터링
│       ├── phase_control.py         # Phase Control + Gates
│       ├── paperclip_client.py      # Paperclip REST 클라이언트
│       ├── platform_integrator.py   # 프로젝트 통합
│       └── config.json              # Paperclip 연동 설정
├── .speckit/                   # Speckit 9프로필 설정
├── .agora/                     # 8역할 팀 설정
├── .specs/tasks.md             # SpecKit 태스크 템플릿
├── SOUL.md                     # 프로젝트 헌장
├── .hermes/governance/config.json  # Paperclip 연동 설정
├── src/                        # 소스 코드
├── tests/                      # 테스트
├── docs/                       # 문서
├── config/                     # 설정
└── scripts/                    # 스크립트
```

---

## 🔑 핵심 파일 설명

### `~/.hermes/config.yaml`
- Hermes 런타임 설정
- 20개 모델 폴백 체인 정의
- NIM 3키 + OpenRouter 3키 = 20개 모델

### `~/.hermes/telegram_bots.yaml`
- 5개 역할 봇 토큰/Chat ID 설정
- 역할별 권한/명령어 정의

### `~/.hermes/governance/` (프로젝트별 복사됨)
- `paperclip_client.py`: Paperclip REST 클라이언트
- `platform_integrator.py`: 프로젝트 통합 레이어
- `multi_bot_gateway.py`: 5개 역할 봇 이벤트 라우팅
- `telegram_paperclip_gateway.py`: Paperclip 모니터링 데몬
- `phase_control.py`: Phase Control + Approval Gates
- `platform_integrator.py`: 프로젝트 통합
- `config.json`: Paperclip 연동 설정

### `.speckit/` (프로젝트별)
- `llm_providers.yaml`: 9개 프로필 모델 라우팅
- `routing_rules.yaml`: 역할별 모델 라우팅 규칙
- `profiles/`: 9개 프로필별 상세 설정

### `.agora/` (프로젝트별)
- `team.json`: 팀 설정
- `workers/*.json`: 8개 역할 워커 설정

### `.specs/tasks.md` (프로젝트별)
- SpecKit 7단계 태스크 템플릿

### `SOUL.md` (프로젝트별)
- 프로젝트 헌장 (목적, 거버넌스, 프로필, 역할, 워크플로)

---

## 📝 템플릿 변수 치환

Jinja2 템플릿에서 사용되는 주요 변수:

```python
{
    "project_name": "MyProject",
    "project_path": "~/projects/MyProject",
    "project_desc": "My AI Project",
    "project_budget_krw": 1000000,
    "issue_prefix": "MYP",
    "paperclip_url": "http://localhost:3001/api",
    "chat_id": "382773750",
    "nim_key_1": "...",
    "or_key_1": "...",
    "coder_model": "thinkingmachines/inkling-small:free",
    "architect_model": "google/gemma-4-31b-it:free",
    # ... 등
}
```

---

## 🔧 개발/디버그용 파일

### `/tests/`
| 파일 | 용도 |
|------|------|
| `test_bootstrap.py` | 부트스트랩 테스트 |
| `test_paperclip.py` | Paperclip 연동 테스트 |
| `test_telegram.py` | Telegram 봇 테스트 |
| `test_multi_bot.py` | 멀티봇 게이트웨이 테스트 |

### `/docker/`
| 파일 | 용도 |
|------|------|
| `Dockerfile.paperclip` | Paperclip 커스텀 이미지 |
| `Dockerfile.hermes` | Hermes 런타임 (선택) |

---

## 📋 파일 생성 순서 (부트스트랩 시)

1. 프로젝트 디렉토리 생성
2. 템플릿 렌더링 (23개 파일)
3. 라이브러리 복사 (4개 파일)
4. 스킬 복사 (7개 스킬 디렉토리)
5. Paperclip 조직 생성
6. Agora 팀/워커 생성
7. Speckit 초기화
8. Phase Control 스킬 활성화
9. Self-Learning 크론 등록
10. 라이브러리/스킬 프로젝트 로컬 복사