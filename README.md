# Universal AI Engineering Platform

> **AGI Level 5 자율 AI 엔지니어링 조직을 모든 프로젝트에 적용하는 범용 플랫폼**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

---

## 🎯 이 플랫폼이 하는 일

**어떤 AI 프로젝트든** 5분 만에 **AGI Level 5 자율 엔지니어링 조직**을 구축합니다.

```
┌─────────────────────────────────────────────────────────────────┐
│                    UNIVERSAL AI PLATFORM                        │
├─────────────────────────────────────────────────────────────────┤
│  📋 Paperclip Governance    │  조직/예산/승인/감사로그 관리      │
│  🤖 Hermes Runtime          │  20개 무료 모델 폴백 체인         │
│  👥 Agora 8-Role Team       │  자율 실행 팀 (리더~라이터)       │
│  🎯 Speckit 9-Profile       │  역할별 모델 라우팅 + SpecKit     │
│  🧠 Self-Learning 7 Skills  │  지속적 자기 진화 파이프라인      │
│  ⚙️ Phase Control + Gates  │  승인 게이트 + 병렬 실행 제어       │
│  📱 Telegram 1:1 DM Alerts  │  내 DM으로만 실시간 알림          │
└─────────────────────────────────────────────────────────────────┘
```

---

## ⚡ 5분 퀵스타트

### 1️⃣ 필수 준비물
| 항목 | 발급처 | 개수 |
|------|--------|------|
| NVIDIA NIM API Key | https://build.nvidia.com | 3개 |
| OpenRouter API Key | https://openrouter.ai/keys | 3개 |
| Telegram Bot Token | @BotFather | 5개 (역할별) |
| Telegram Chat ID | @userinfobot | 1개 (내 DM) |

### 2️⃣ 원클릭 설치

```bash
# 1. 레포 클론
git clone https://github.com/krill0188/universal-ai-platform.git
cd universal-ai-platform

# 2. 환경변수 설정
cp .env.template .env
# .env 파일을 열어서 위 발급받은 모든 키/토큰/ID 입력

# 3. 원클릭 부트스트랩 (프로젝트명/경로/설명/예산만 입력)
make bootstrap PROJECT_NAME=MyProject PROJECT_PATH=~/projects/MyProject \
  PROJECT_DESC="My AI Project" PROJECT_BUDGET_KRW=20000

# 4. 데몬 시작
make daemon-start

# 5. 검증
make verify
```

---

## 🏗️ 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────────┐
│  .universal-ai-platform/                                        │
├─────────────────────────────────────────────────────────────────┤
│  scripts/              # 부트스트랩, 데몬, 크론, 검증            │
│  lib/                  # 공통 라이브러리 (Paperclip, Telegram)    │
│  templates/            # Jinja2 템플릿 (핵심!)                   │
│  skills/               # 7개 Self-Learning 스킬                  │
│  docker/               # Docker 설정                            │
└─────────────────────────────────────────────────────────────────┘
          │
          ▼ 부트스트랩 실행 시
┌─────────────────────────────────────────────────────────────────┐
│  ~/projects/MyProject/                                          │
├─────────────────────────────────────────────────────────────────┤
│  .hermes/                                                       │
│  ├── config.yaml              # Hermes 20모델 폴백체인         │
│   ├── telegram_bots.yaml      # 5개 역할 봇 설정               │
│   └── governance/             # 프로젝트 거버넌스              │
│       ├── multi_bot_gateway.py    # 이벤트 라우팅 (9개 타입)   │
│       ├── telegram_paperclip_gateway.py  # Paperclip 모니터링 │
│       ├── phase_control.py         # Phase Control + Gates    │
│       ├── paperclip_client.py      # Paperclip REST 클라이언트 │
│       └── platform_integrator.py   # 프로젝트 통합             │
│   .speckit/                   # Speckit 9프로필 설정           │
│   .agora/                     # 8역할 팀 설정                  │
│   .specs/tasks.md             # SpecKit 태스크 템플릿          │
│   SOUL.md                     # 프로젝트 헌장                  │
│   .hermes/governance/config.json  # Paperclip 연동 설정        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 5개 역할 봇 (Telegram 1:1 DM)

| 봇 | 역할 | 모델 | 권한 |
|----|------|------|------|
| 🔬 **Researcher** | 기술 조사/논문/트렌드 | qwen3.8-27b | 검색, 요약, 트렌드 분석 |
| 🏗️ **Architect** | 아키텍처 설계/승인 | gemma-4-31b | 설계, 다이어그램, ADR, 승인 |
| 💻 **Coder** | 구현/리팩토링/디버그 | inkling-small | 코드 생성, 리뷰, 수정, 테스트 |
| 👁️ **Reviewer** | 코드 리뷰/보안/승인 | inkling-small | 리뷰, 보안 스캔, 승인/거절 |
| 🧪 **Tester** | 테스트 생성/실행/커버리지 | inkling-small | 테스트 생성, 실행, 벤치마크 |

> **모든 알림은 내 Telegram DM(1:1)으로만 옵니다.** 그룹/채널 불필요.

---

## 📋 주요 기능

| 기능 | 설명 |
|------|------|
| **Paperclip Governance** | 조직/예산/승인게이트/감사로그 REST API |
| **20모델 폴백체인** | NIM 3키 + OpenRouter 3키 = 20개 무료 모델 자동 폴백 |
| **역할별 라우팅** | 역할에 최적화된 모델 자동 선택 |
| **Phase Control** | Phase 전환 시 승인 게이트 자동 요청 |
| **승인 게이트** | 예산/Phase/보안 승인 → Telegram DM으로 즉시 알림 |
| **Self-Learning** | 7개 스킬로 지속적 자기 진화 (크론 자동 실행) |
| **Telegram DM** | 모든 알림을 내 DM으로만 실시간 수신 |

---

## 📚 문서

| 문서 | 설명 |
|------|------|
| [INSTALL.md](INSTALL.md) | 상세 설치 가이드 (OS별, 문제해결) |
| [CONFIG.md](CONFIG.md) | 설정 상세 (모델, 라우팅, 크론, 권한) |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 시스템 아키텍처 상세 |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | 자주 발생하는 문제와 해결 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 기여 가이드 |

---

## 🛠️ Makefile 주요 명령어

```bash
make install          # 필수 도구 설치 (최초 1회)
make bootstrap        # 프로젝트 부트스트랩 (메인)
make up               # Paperclip + DB + Redis 시작
make daemon-start     # Paperclip 게이트웨이 데몬 시작
make setup-crons      # Self-Learning 크론 등록
make verify           # 설치 검증
make status           # 전체 상태 확인
make logs             # Paperclip 로그 보기
make daemon-logs      # 게이트웨이 데몬 로그
make clean            # 전체 정리 (컨테이너 + 볼륨)
```

---

## 🔧 설정 파일 위치

```
~/.hermes/
├── config.yaml              # Hermes 20모델 폴백체인
├── telegram_bots.yaml       # 5개 역할 봇 설정
├── lib/                     # 공통 라이브러리
│   ├── paperclip_client.py
│   ├── platform_integrator.py
│   ├── multi_bot_gateway.py
│   └── telegram_paperclip_gateway.py
└── skills/                  # 7개 Self-Learning 스킬

~/projects/MyProject/.hermes/governance/
├── telegram_bots.yaml
├── multi_bot_gateway.py
├── telegram_paperclip_gateway.py
├── phase_control.py
├── paperclip_client.py
├── platform_integrator.py
└── config.json
```

---

## 🤝 기여하기

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

자세한 내용은 [CONTRIBUTING.md](CONTRIBUTING.md) 참조.

---

## 📄 라이선스

MIT License - 자세한 내용은 [LICENSE](LICENSE) 참조.

---

## ⭐ Star History

이 프로젝트가 유용하다면 ⭐ Star를 눌러주세요!

---

**Made with ❤️ for AI Engineers everywhere**