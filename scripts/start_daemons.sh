#!/bin/bash
# Paperclip + 데몬 시작 스크립트

set -e

PROJECT_NAME=${1:-MyProject}
PROJECT_PATH=${2:-~/projects/$PROJECT_NAME}

echo "🚀 Starting daemons for $PROJECT_NAME"

cd "$PROJECT_PATH"

# 1. Paperclip + DB + Redis 시작
echo "🐳 Starting Paperclip + DB + Redis..."
docker-compose up -d

# Paperclip 준비 대기
echo "⏳ Waiting for Paperclip to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:3001/api/liveness | grep -q '"status":"ok"'; then
        echo "✅ Paperclip is ready"
        break
    fi
    sleep 2
done

# 2. Paperclip 조직 ID 가져오기
COMPANY_ID=$(curl -s http://localhost:3001/api/companies | jq -r ".[] | select(.name==\"$PROJECT_NAME\") | .id")
if [ -z "$COMPANY_ID" ] || [ "$COMPANY_ID" = "null" ]; then
    echo "❌ Company ID not found for $PROJECT_NAME"
    exit 1
fi
echo "📋 Company ID: $COMPANY_ID"

# 3. Paperclip 게이트웨이 데몬 시작
echo "🔔 Starting Paperclip gateway daemon..."
nohup python3 .hermes/governance/telegram_paperclip_gateway.py \
    --bot-token "$TELEGRAM_ALERT_BOT_TOKEN" \
    --chat-id "$TELEGRAM_CHAT_ID" \
    --company-id "$COMPANY_ID" \
    --project "$PROJECT_NAME" \
    --mode daemon \
    --interval 60 > ~/paperclip_gateway.log 2>&1 &

GATEWAY_PID=$!
echo "✅ Paperclip gateway daemon started (PID: $GATEWAY_PID)"

# 4. Multi-bot gateway 테스트
echo "🤖 Testing multi-bot gateway..."
python3 .hermes/governance/multi_bot_gateway.py event phase_transition <<< '{"phase": 1, "name": "Test", "status": "started"}'

echo ""
echo "✅ All daemons started!"
echo "   Paperclip: http://localhost:3001"
echo "   Gateway PID: $GATEWAY_PID"
echo "   Logs: tail -f ~/paperclip_gateway.log"
echo ""
echo "To stop: make daemon-stop"