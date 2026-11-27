# Installation Guide

> Universal AI Engineering Platform 상세 설치 가이드

---

## 🖥️ 지원 환경

| OS | 상태 | 비고 |
|----|------|------|
| Ubuntu 20.04/22.04/24.04 | ✅ 완전 지원 | 권장 |
| Debian 11/12 | ✅ 완전 지원 | |
| WSL2 (Windows 10/11) | ✅ 완전 지원 | Docker Desktop 필요 |
| macOS (Intel/Apple Silicon) | ✅ 완전 지원 | Docker Desktop 필요 |
| RHEL/CentOS/Rocky/Alma | ⚠️ 테스트 필요 | 패키지 매니저 차이 |

---

## 1️⃣ 사전 요구사항

### 시스템 요구사항
- **RAM**: 8GB 이상 (16GB 권장)
- **Disk**: 20GB 이상 여유 공간
- **CPU**: 4코어 이상
- **Network**: 인터넷 연결 (API 키 발급/모델 다운로드용)

### 필수 계정/키 발급 (사전 준비)

| 서비스 | URL | 발급 항목 | 개수 |
|--------|-----|-----------|------|
| **NVIDIA NIM** | https://build.nvidia.com | API Key | 3개 |
| **OpenRouter** | https://openrouter.ai/keys | API Key | 3개 |
| **Telegram Bot** | @BotFather | Bot Token | 5개 |
| **Telegram ID** | @userinfobot | Chat ID | 1개 |

> ⚠️ **중요**: 모든 키/토큰은 `.env` 파일에만 저장하고 **절대 Git에 커밋하지 마세요!**

---

## 2️⃣ OS별 설치

### Ubuntu / Debian / WSL2

```bash
# 1. 시스템 패키지 업데이트 및 필수 도구 설치
sudo apt update && sudo apt install -y \
    python3 python3-pip python3-venv \
    nodejs npm \
    git curl jq \
    docker.io docker-compose \
    postgresql-client redis-tools \
    build-essential libssl-dev libffi-dev

# Docker 권한 설정 (로그아웃 후 재로그인 필요)
sudo usermod -aG docker $USER

# Python 패키지
pip3 install --upgrade pip jinja2 pyyaml psycopg2-binary redis docker requests

# Node.js 버전 확인 (18+ 권장)
node --version  # v18.x.x 이상이어야 함
```

### macOS (Homebrew)

```bash
# Homebrew 설치 안 되어 있으면 먼저 설치
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 필수 도구 설치
brew install python node git docker docker-compose \
    postgresql redis jq

# Docker Desktop 설치 필수 (https://www.docker.com/products/docker-desktop)
# 설치 후 Docker Desktop 실행 필수!

# Python 패키지
pip3 install --upgrade pip jinja2 pyyaml psycopg2-binary redis docker requests
```

### Windows (WSL2 권장)

```powershell
# 1. WSL2 설치 (관리자 PowerShell)
wsl --install -d Ubuntu

# 2. Ubuntu 재시작 후 위 Ubuntu 설치 절차 동일 진행

# 또는 Chocolatey 사용
choco install python nodejs git docker-desktop
# Docker Desktop 실행 필수!
```

---

## 2️⃣ 레포지토리 클론 및 설정

```bash
# 1. 레포지토리 클론
git clone https://github.com/krill0188/universal-ai-platform.git
cd universal-ai-platform

# 2. 환경변수 템플릿 복사
cp .env.template .env

# 3. .env 파일 편집 (필수!)
# 아래 필수 항목들을 본인 값으로 채우세요:
# - NVIDIA_API_KEY, HERMES_NIM_KEY_2, HERMES_NIM_KEY_3
# - OPENROUTER_API_KEY, HERMES_OR_KEY_2, HERMES_OR_KEY_3
# - TELEGRAM_ALERT_BOT_TOKEN ~ TELEGRAM_TESTER_BOT_TOKEN (5개)
# - TELEGRAM_CHAT_ID
# - PROJECT_NAME, PROJECT_PATH, PROJECT_DESC, PROJECT_BUDGET_KRW

# 편집기 열기
code .env  # VS Code
# 또는
vim .env   # Vim
nano .env  # Nano
```

### .env 필수 입력 항목 체크리스트

```bash
# 필수 (모두 채워야 함)
✅ NVIDIA_API_KEY=
✅ HERMES_NIM_KEY_2=
✅ HERMES_NIM_KEY_3=
✅ OPENROUTER_API_KEY=
✅ HERMES_OR_KEY_2=
✅ HERMES_OR_KEY_3=
✅ TELEGRAM_ALERT_BOT_TOKEN=
✅ TELEGRAM_RESEARCHER_BOT_TOKEN=
✅ TELEGRAM_ARCHITECT_BOT_TOKEN=
✅ TELEGRAM_CODER_BOT_TOKEN=
✅ TELEGRAM_REVIEWER_BOT_TOKEN=
✅ TELEGRAM_TESTER_BOT_TOKEN=
✅ TELEGRAM_CHAT_ID=
✅ PROJECT_NAME=
✅ PROJECT_PATH=
✅ PROJECT_DESC=
✅ PROJECT_BUDGET_KRW=
```

---

## 3️⃣ 원클릭 부트스트랩

```bash
# 기본 사용법
make bootstrap PROJECT_NAME=MyProject PROJECT_PATH=~/projects/MyProject \
  PROJECT_DESC="My AI Project" PROJECT_BUDGET_KRW=20000

# 또는 변수 설정 후 실행
export PROJECT_NAME=MyProject
export PROJECT_PATH=~/projects/MyProject
export PROJECT_DESC="My AI Project"
export PROJECT_BUDGET_KRW=20000
make bootstrap
```

### 부트스트랩이 하는 일

1. **프로젝트 디렉토리 생성** (`~/projects/MyProject`)
2. **템플릿 렌더링** → `.hermes/config.yaml`, `telegram_bots.yaml`, `.speckit/`, `.agora/`, `.specs/tasks.md`, `SOUL.md` 등 생성
3. **라이브러리 복사** → `paperclip_client.py`, `platform_integrator.py`, `multi_bot_gateway.py`, `telegram_paperclip_gateway.py`
4. **스킬 복사** → 7개 Self-Learning 스킬
4. **Paperclip 온보딩** → 조직 생성, 예산 설정
5. **Agora 팀 생성** → 8개 역할 워커 생성
5. **Speckit 초기화** → 9개 프로필, 라우팅 규칙
5. **Phase Control** 스킬 활성화
6. **Self-Learning 크론** 6개 등록
6. **라이브러리/스킬** 프로젝트 로컬 복사

---

## 4️⃣ 서비스 시작 및 검증

```bash
# 1. Paperclip + DB + Redis 시작
make up

# 2. Paperclip 상태 확인
make paperclip-status
# {"status":"ok","commit":"..."}

# 3. 조직 확인
make paperclip-companies

# 4. Paperclip 게이트웨이 데몬 시작
make daemon-start

# 5. Self-Learning 크론 등록
make setup-crons

# 5. 전체 검증
make verify

# 6. 상태 확인
make status
```

### 검증 체크리스트

```bash
# ✅ Paperclip 헬스체크
curl -s http://localhost:3001/api/liveness
# {"status":"ok","commit":"..."}

# ✅ 조직 생성 확인
curl -s http://localhost:3001/api/companies | jq .

# ✅ Telegram 봇 테스트 (각 봇이 DM 보내는지 확인)
python3 -c "
from multi_bot_gateway import MultiBotGateway
g = MultiBotGateway()
g.route_event('test_request', {'phase':'1','tests':['test']})
"

# ✅ 크론 등록 확인
crontab -l | grep -E '(bg_reviewer|vector|exp_replay|prompt|learning|skill)'
# 6개 라인 출력되어야 함

# ✅ Paperclip 조직 확인
curl -s http://localhost:3001/api/companies | jq .
```

---

## 🔧 문제해결 (자주 발생하는 이슈)

| 증상 | 원인 | 해결 |
|------|------|------|
| `make install` 실패 | 패키지 매니저 잠금 | `sudo rm /var/lib/apt/lists/lock` 후 재시도 |
| Docker 권한 오류 | docker 그룹 미적용 | `sudo usermod -aG docker $USER` 후 **재로그인** |
| Paperclip 404/연결실패 | 포트 충돌/미실행 | `lsof -i:3001` 확인 후 `make down && make up` |
| Telegram 봇 응답 없음 | 토큰/Chat ID 오류 | `curl https://api.telegram.org/bot<TOKEN>/getMe`로 토큰 검증 |
| `make bootstrap` 권한 오류 | 디렉토리 권한 | `sudo chown -R $USER:$USER ~/.hermes` |
| 크론 실행 안됨 | PATH 문제 | `crontab -e` → 상단에 `PATH=/usr/local/bin:/usr/bin:/bin` 추가 |
| Paperclip DB 락 | 프로세스 중복 | `pkill -f paperclip`, `rm ~/.paperclip/instances/default/db/postmaster.pid` |
| 모델 폴백 안됨 | API 키 만료/오타 | `.env` 키 값 재확인, NVIDIA/OpenRouter 콘솔에서 키 상태 확인 |
| Telegram 메시지 안옴 | Chat ID 오타 | `@userinfobot`으로 실제 ID 재확인 |

---

## 🗑️ 완전 제거 (재설치 시)

```bash
# 1. 컨테이너 + 볼륨 완전 제거
make clean

# 2. 프로젝트 디렉토리 제거
rm -rf ~/projects/MyProject

# 3. Hermes 전역 설정 제거
rm -rf ~/.hermes

# 4. 크론 제거
crontab -l | grep -v self-learning | crontab -

# 5. Docker 시스템 정리
docker system prune -a -f
```

---

## 📞 추가 도움

- **GitHub Issues**: https://github.com/krill0188/universal-ai-platform/issues
- **Discussions**: https://github.com/krill0188/universal-ai-platform/discussions
- **Wiki**: https://github.com/krill0188/universal-ai-platform/wiki