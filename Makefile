# Universal AI Platform - Makefile
# 사용법: make help

.PHONY: help install bootstrap up down restart status verify logs clean daemon-start daemon-stop daemon-logs setup-crons paperclip-status paperclip-companies

# 기본 변수
PROJECT_NAME ?= MyProject
PROJECT_PATH ?= $(HOME)/projects/$(PROJECT_NAME)
COMPOSE_FILE = docker-compose.yml

# 색상
GREEN  := \033[0;32m
YELLOW := \033[1;33m
RED    := \033[0;31m
NC     := \033[0m

help: ## 도움말 표시
	@echo "$(GREEN)Universal AI Engineering Platform$(NC)"
	@echo ""
	@echo "사용법: make <target>"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z_-]+:.*##/ {printf "  \033[0;32m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# -----------------------------------------------------------------------------
# 설치 및 부트스트랩
# -----------------------------------------------------------------------------
install: ## 필수 도구 설치 (Ubuntu/WSL2)
	@echo "$(GREEN)[1/4] 시스템 패키지 설치...$(NC)"
	sudo apt update && sudo apt install -y \
		python3 python3-pip python3-venv \
		nodejs npm \
		git curl jq \
		docker.io docker-compose \
		postgresql-client redis-tools
	@echo "$(GREEN)[2/4] Python 패키지 설치...$(NC)"
	pip3 install --upgrade pip jinja2 pyyaml psycopg2-binary redis docker requests
	@echo "$(GREEN)[3/4] Global npm 패키지 설치...$(NC)"
	sudo npm install -g paperclipai
	@echo "$(GREEN)[4/4] Hermes CLI 설치...$(NC)"
	curl -fsSL https://hermes-agent.ai/install.sh | bash || pip3 install hermes-agent
	@echo "$(GREEN)✅ 설치 완료!$(NC)"

setup-env: ## .env 파일 생성 (템플릿 복사)
	@if [ ! -f .env ]; then \
		cp .env.template .env; \
		echo "$(GREEN)✅ .env 생성됨 - 이제 .env 파일을 편집하여 본인 키/토큰을 입력하세요$(NC)"; \
	else \
		echo "$(YELLOW)⚠️ .env 이미 존재함$(NC)"; \
	fi

bootstrap: setup-env ## 프로젝트 부트스트랩 (메인 명령)
	@echo "$(GREEN)🚀 부트스트랩 시작: $(PROJECT_NAME)$(NC)"
	python3 scripts/bootstrap.py \
		--project "$(PROJECT_NAME)" \
		--path "$(PROJECT_PATH)" \
		--desc "$(PROJECT_DESC)" \
		--budget "$(PROJECT_BUDGET_KRW)"
	@echo "$(GREEN)✅ 부트스트랩 완료!$(NC)"

# -----------------------------------------------------------------------------
# Docker / Paperclip
# -----------------------------------------------------------------------------
up: ## Docker 컨테이너 시작
	@echo "$(GREEN)🐳 Docker 컨테이너 시작...$(NC)"
	docker-compose -f $(COMPOSE_FILE) up -d
	@echo "$(GREEN)✅ 컨테이너 시작됨$(NC)"

down: ## Docker 컨테이너 중지
	@echo "$(YELLOW)🛑 Docker 컨테이너 중지...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down

restart: down up ## 재시작

logs: ## Paperclip 로그 확인
	docker-compose -f $(COMPOSE_FILE) logs -f paperclip

paperclip-status: ## Paperclip 상태 확인
	@curl -s http://localhost:$(PAPERCLIP_PORT:-3001)/api/liveness | jq .

paperclip-companies: ## Paperclip 조직 목록
	@curl -s http://localhost:$(PAPERCLIP_PORT:-3001)/api/companies | jq .

# -----------------------------------------------------------------------------
# 데몬 관리
# -----------------------------------------------------------------------------
daemon-start: ## Paperclip 게이트웨이 데몬 시작
	@echo "$(GREEN)🔔 Paperclip 게이트웨이 데몬 시작...$(NC)"
	cd $(PROJECT_PATH) && nohup python3 .hermes/governance/telegram_paperclip_gateway.py \
		--bot-token "$$TELEGRAM_ALERT_BOT_TOKEN" \
		--chat-id "$$TELEGRAM_CHAT_ID" \
		--company-id "$$(curl -s http://localhost:3001/api/companies | jq -r '.[] | select(.name=="$(PROJECT_NAME)") | .id')" \
		--project "$(PROJECT_NAME)" \
		--mode daemon --interval 60 > ~/paperclip_gateway.log 2>&1 &
	@echo "$(GREEN)✅ 데몬 시작됨 (PID: $$!)$(NC)"

daemon-stop: ## Paperclip 게이트웨이 데몬 중지
	@pkill -f "telegram_paperclip_gateway.py" && echo "$(GREEN)✅ 데몬 중지됨$(NC)" || echo "$(YELLOW)⚠️ 실행 중인 데몬 없음$(NC)"

daemon-logs: ## 데몬 로그 확인
	@tail -f ~/paperclip_gateway.log

# -----------------------------------------------------------------------------
# 크론 / 스킬
# -----------------------------------------------------------------------------
setup-crons: ## Self-Learning 크론 등록
	@echo "$(GREEN)⏰ Self-Learning 크론 등록...$(NC)"
	./scripts/setup_crons.sh "$(PROJECT_NAME)" "$(PROJECT_PATH)"
	@echo "$(GREEN)✅ 크론 등록 완료$(NC)"
	@crontab -l | grep -E '(bg_reviewer|vector|exp_replay|prompt|learning|skill)'

# -----------------------------------------------------------------------------
# 검증
# -----------------------------------------------------------------------------
verify: ## 설치 검증
	@echo "$(GREEN)🔍 설치 검증 시작...$(NC)"
	python3 scripts/verify.py --project "$(PROJECT_NAME)" --path "$(PROJECT_PATH)"

status: ## 전체 상태 확인
	@echo "$(GREEN)=== System Status ===$(NC)"
	@echo "$(YELLOW)Docker:$(NC)" && docker-compose ps
	@echo "$(YELLOW)Paperclip:$(NC)" && curl -s http://localhost:3001/api/liveness | jq -r '.status'
	@echo "$(YELLOW)Crons:$(NC)" && crontab -l | grep -c self-learning || echo "0"
	@echo "$(YELLOW)Project:$(NC)" && ls -la $(PROJECT_PATH)/.hermes/governance/ 2>/dev/null | head -10

# -----------------------------------------------------------------------------
# 정리
# -----------------------------------------------------------------------------
clean: down ## 전체 정리 (컨테이너 + 볼륨)
	@echo "$(RED)🗑️ 전체 정리...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down -v --remove-orphans
	docker system prune -f

# -----------------------------------------------------------------------------
# 개발/디버그
# -----------------------------------------------------------------------------
test: ## 테스트 실행
	python3 -m pytest tests/ -v

shell: ## 프로젝트 컨테이너 쉘 진입
	docker-compose exec paperclip sh

# 기본 타겟
.DEFAULT_GOAL := help