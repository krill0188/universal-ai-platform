# Troubleshooting Guide

> Universal AI Platform - 자주 발생하는 문제와 해결 방법

---

## 🚨 긴급 체크리스트 (문제 발생 시 최우선 확인)

```bash
# 1. Paperclip 헬스체크
curl -s http://localhost:3001/api/liveness
# 기대: {"status":"ok","commit":"..."}

# 2. Docker 컨테이너 상태
docker-compose ps
# 모든 서비스가 Up 상태여야 함

# 2. 환경변수 로드 확인
cat .env | grep -E '(NVIDIA|OPENROUTER|TELEGRAM)' | head -20
# 모든 필수 값이 채워져 있어야 함

# 4. 크론 실행 상태
crontab -l | grep -E '(bg_reviewer|vector|exp_replay|prompt|learning|skill)'
# 6개 라인 출력되어야 함
```

---

## 🔴 Critical Issues (즉시 해결 필요)

### 1. Paperclip 서버가 시작되지 않음 / 404 에러

**증상**:
```
curl http://localhost:3001/api/liveness
# curl: (7) Failed to connect to localhost port 3001: Connection refused
# 또는 404 Not Found
```

**원인별 해결**:

| 원인 | 확인 명령 | 해결 |
|------|-----------|------|
| 포트 충돌 | `lsof -i:3001` | 충돌 프로세스 종료 후 `make restart` |
| 컨테이너 미실행 | `docker-compose ps` | `make up` |
| DB 미준비 | `docker-compose logs db` | `make down && make up` (DB 헬스체크 대기) |
| 포트 바인딩 실패 | `docker-compose logs paperclip` | 포트 3001 사용 중인지 확인 |
| Node.js 버전 | `node --version` | Node 18+ 필수 |

**해결 순서**:
```bash
# 1. 기존 프로세스 정리
pkill -f "paperclip"
pkill -f "node dist/index.js"

# 2. Docker 완전 재시작
make down
docker system prune -f
make up

# 3. 로그 확인
make logs
```

---

### 2. Telegram 봇이 메시지를 보내지 않음

**증상**: `make verify` 또는 테스트 시 DM이 오지 않음

**체크리스트**:
```bash
# 1. 봇 토큰 유효성 검증 (각 봇별)
curl https://api.telegram.org/bot<TELEGRAM_ALERT_BOT_TOKEN>/getMe
curl https://api.telegram.org/bot<TELEGRAM_RESEARCHER_BOT_TOKEN>/getMe
# ... 5개 봇 모두 확인
# 기대: {"ok":true,"result":{"id":...,"username":"agent_xxx_BOT",...}}

# 2. Chat ID 정확성 확인
curl https://api.telegram.org/bot<TELEGRAM_ALERT_BOT_TOKEN>/sendMessage \
  -d chat_id=<TELEGRAM_CHAT_ID> \
  -d text="test"
# 기대: {"ok":true,"result":{"message_id":...}}

# 3. 봇이 차단되지 않았는지 확인
# 텔레그램에서 봇 검색 → 시작 → 메시지 전송 테스트
```

**흔한 실수**:
| 실수 | 올바른 값 |
|------|-----------|
| Chat ID에 `@username` 입력 | 숫자만 (예: `382773750`) |
| Bot Token에 공백 포함 | 토큰 전체 복사 (공백 없음) |
| `.env`에 주석(`#`) 포함된 값 | 주석 제거 후 값만 입력 |
| 줄바꿈/공백 포함 | `cat .env | grep TELEGRAM` 으로 확인 |

---

### 3. 모델 폴백이 작동하지 않음 (계속 같은 모델만 사용)

**증상**: API 키 오류에도 폴백되지 않고 에러 반환

**확인 사항**:
```bash
# 1. API 키 유효성 확인
curl -H "Authorization: Bearer $NVIDIA_API_KEY" \
  https://integrate.api.nvidia.com/v1/models

curl -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  https://openrouter.ai/api/v1/models

# 2. 키 만료/할당량 확인
# NVIDIA: https://build.nvidia.com → My API Keys
# OpenRouter: https://openrouter.ai/keys → Usage

# 3. 키 형식 확인 (공백/줄바꿈 없음)
cat .env | grep -E '(NVIDIA|OPENROUTER)' | cat -A
# 줄 끝에 $ 만 있어야 함 (^M 없음)
```

**해결**:
```bash
# 키 재발급 후 .env 업데이트
# NVIDIA: https://build.nvidia.com → API Keys → Regenerate
# OpenRouter: https://openrouter.ai/keys → Regenerate

# .env 수정 후
make daemon-stop && make daemon-start
```

---

### 4. Docker 권한 오류 / Permission Denied

**증상**:
```
docker: Got permission denied while trying to connect to the Docker daemon socket
```

**해결**:
```bash
# 1. docker 그룹 추가
sudo usermod -aG docker $USER

# 2. 반드시 재로그인 (또는 재부팅)
# 로그아웃 → 로그인 또는 재부팅

# 3. 확인
docker ps
# 에러 없이 컨테이너 목록 나와야 함
```

---

### 5. Paperclip DB 락 / 중복 실행

**증상**:
```
Error: Another Paperclip instance is already running
# 또는
FATAL:  lock file "postmaster.pid" already exists
```

**해결**:
```bash
# 1. 기존 프로세스 종료
pkill -f "paperclip"
pkill -f "node dist/index.js"

# 3. 락 파일 제거
rm -f ~/.paperclip/instances/default/db/postmaster.pid

# 4. Docker 볼륨 정리 후 재시작
make down
docker volume rm universal-ai-platform_postgres-data  # 필요시
make up
```

---

### 6. 크론 작업이 실행되지 않음

**증상**: `crontab -l`에는 있는데 로그가 안 남음

**원인별 해결**:

| 원인 | 확인 | 해결 |
|------|------|------|
| PATH 누락 | `crontab -l` 상단 확인 | `PATH=/usr/local/bin:/usr/bin:/bin` 추가 |
| 작업 디렉토리 | `cd` 명령 누락 | `cd /path/to/project && python3 ...` |
| Python 경로 | `which python3` | 절대경로 사용 `/usr/bin/python3` |
| 권한 | 스크립트 실행 권한 | `chmod +x script.py` |
| 환경변수 | `env` 출력 확인 | crontab 상단에 환경변수 export |

**올바른 crontab 예시**:
```bash
# crontab -e
PATH=/usr/local/bin:/usr/bin:/bin
HOME=/home/username

# Universal AI Platform - Self-Learning
0 */6 * * * cd /home/username/projects/MyProject && /usr/bin/python3 /home/username/.hermes/skills/self-learning/background-reviewer/scripts/background_reviewer.py --project MyProject >> /tmp/bg_reviewer.log 2>&1
0 3 * * * cd /home/username/projects/MyProject && /usr/bin/python3 /home/username/.hermes/skills/self-learning/vector-knowledge/scripts/vector_knowledge.py --project MyProject --incremental >> /tmp/vector_knowledge.log 2>&1
```

---

### 7. 모델 응답이 느림 / 타임아웃

**증상**: 요청 후 60초 이상 대기 후 에러

**해결**:
```bash
# 1. 타임아웃 설정 확인
# Hermes config에서 timeout 증가
# lib/multi_bot_gateway.py 에서 timeout 파라미터 조정

# 2. 더 가벼운 모델로 폴백 유도
# .env에서 무거운 모델 키 비우기 (폴백 유도)
HERMES_NIM_KEY_2=  # 비우면 해당 키 사용 안 함

# 3. 더 가벼운 모델 우선순위 조정
# templates/hermes/config.yaml.j2에서 순서 변경
```

---

### 8. 크론/데몬 로그가 쌓여 디스크 꽉 참

**증상**: `df -h`에서 디스크 100%

**해결**:
```bash
# 1. 로그 로테이션 설정
# /etc/logrotate.d/universal-ai 생성:
cat > /etc/logrotate.d/universal-ai << 'EOF'
/home/username/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 username username
}
EOF

# 2. 주기적 정리 크론 추가
0 2 * * * find /tmp -name "*.log" -mtime +7 -delete
0 3 * * 0 docker system prune -f

# 3. 즉시 정리
find /tmp -name "*.log" -mtime +7 -delete
docker system prune -f
```

---

## 🟡 Warning Issues (주의 필요)

### 1. Paperclip 조직이 생성되지 않음

```bash
# hermes paperclip onboard -y --run 실행 시 에러
# → Paperclip 서버가 완전히 준비된 후 실행
# make up 후 30초 대기 후 실행
sleep 30 && make bootstrap
```

### 2. Agora 워커 생성 실패

```bash
# hermes agora create_worker 에러
# → hermes 버전 확인 후 업데이트
pip3 install --upgrade hermes-agent
# 또는
curl -fsSL https://hermes-agent.ai/install.sh | bash
```

### 3. Speckit 초기화 실패

```bash
# hermes speckit init 에러
# → .speckit 디렉토리 권한 확인
chmod -R 755 ~/projects/MyProject/.speckit
# 또는 기존 .speckit 삭제 후 재실행
rm -rf ~/projects/MyProject/.speckit && make bootstrap
```

### 4. Self-Learning 스킬 import 에러

```bash
# ModuleNotFoundError: No module named 'skills'
# → PYTHONPATH 설정
export PYTHONPATH=/home/username/.hermes/skills:$PYTHONPATH
# 또는 crontab에 추가:
# PYTHONPATH=/home/username/.hermes/skills:$PYTHONPATH
```

---

## 🟢 Info Issues (정보성)

### 1. 알림이 중복으로 옴

**원인**: 상태 파일(`~/.hermes/state/telegram_gateway_state.json`)에 이미 처리된 approval ID가 없음

**해결**:
```bash
# 상태 파일 초기화
rm ~/.hermes/state/telegram_gateway_state.json
make daemon-start
```

### 2. 승인 게이트가 자동으로 생성되지 않음

**원인**: Phase 완료 체크 로직에서 `is_complete: false` 반환

**확인**:
```bash
cd ~/projects/MyProject
python3 .hermes/governance/phase_control.py MyProject check 3
# is_complete: true 여야 다음 Phase 승인 요청 생성
```

### 3. Telegram 봇 명령어(`/approve` 등) 작동 안 함

**원인**: `multi_bot_gateway.py`의 `handle_command` 미사용 또는 권한 체크 실패

**해결**:
```bash
# 1. Chat ID 권한 확인
python3 -c "
from multi_bot_gateway import MultiBotGateway
g = MultiBotGateway()
bot = g.bots['reviewer']
print(bot.check_permission('382773750'))  # True여야 함
"
```

---

## 📋 진단 명령어 모음

```bash
# 전체 시스템 한 번에 진단
make status

# 개별 진단
make paperclip-status      # Paperclip 헬스체크
make verify                # 전체 검증
crontab -l | grep -c self-learning  # 크론 개수 확인
docker-compose ps          # 컨테이너 상태
docker-compose logs paperclip --tail=50  # 최근 로그
tail -f ~/paperclip_gateway.log        # 게이트웨이 데몬 로그
ps aux | grep -E '(paperclip|node|python)'  # 프로세스 확인
lsof -i:3001              # 포트 3001 사용 확인
netstat -tlnp | grep 3001  # 포트 리스닝 확인
```

---

## 📞 지원 요청 시 포함할 정보

GitHub Issue 생성 시 다음 정보 포함:

```markdown
## 환경 정보
- OS: Ubuntu 22.04 / macOS 14 / WSL2
- Docker 버전: `docker --version`
- Node 버전: `node --version`
- Python 버전: `python3 --version`

## 에러 로그
\`\`\`bash
# 관련 로그 붙여넣기 (민감정보 마스킹)
\`\`\`

## 재현 단계
1. ...
2. ...
3. ...

## 예상 동작 vs 실제 동작
- 예상: ...
- 실제: ...

## 시도한 해결 방법
- ...
```

---

## 🔗 유용한 링크

- [Paperclip API Docs](https://paperclip.ai/docs)
- [Hermes Agent Docs](https://hermes-agent.ai/docs)
- [OpenRouter Models](https://openrouter.ai/models)
- [NVIDIA NIM](https://build.nvidia.com)
- [Telegram Bot API](https://core.telegram.org/bots/api)