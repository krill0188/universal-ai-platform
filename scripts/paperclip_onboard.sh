#!/bin/bash
# Paperclip 온보딩 스크립트
# 사용법: ./paperclip_onboard.sh <project_name> [budget_krw]

set -e

PROJECT_NAME=${1:-MyProject}
BUDGET_KRW=${2:-10000}

echo "🏢 Paperclip 온보딩: $PROJECT_NAME (예산: ${BUDGET_KRW} KRW/월)"

# Paperclip 서버 확인
echo "🔍 Paperclip 서버 확인..."
for i in {1..30}; do
    if curl -s http://localhost:3001/api/liveness | grep -q '"status":"ok"'; then
        echo "✅ Paperclip 서버 준비됨"
        break
    fi
    sleep 2
done

# 조직 생성
echo "🏢 조직 생성 중..."
hermes paperclip onboard -y --run

# 조직 ID 가져오기
COMPANY_ID=$(curl -s http://localhost:3001/api/companies | jq -r ".[] | select(.name==\"$PROJECT_NAME\") | .id")
if [ -z "$COMPANY_ID" ] || [ "$COMPANY_ID" = "null" ]; then
    echo "❌ 조직 생성 실패 또는 조직을 찾을 수 없음"
    exit 1
fi

echo "✅ 조직 생성됨: $COMPANY_ID"

# 예산 설정 (cents 단위)
BUDGET_CENTS=$((BUDGET_KRW * 100))
echo "💰 예산 설정: ${BUDGET_KRW} KRW/월 (${BUDGET_CENTS} cents)"

# 예산 구독 설정
curl -s -X POST "http://localhost:3001/api/companies/$COMPANY_ID/costs/subscriptions" \
  -H "Content-Type: application/json" \
  -d "{\"monthlyCents\": $BUDGET_CENTS, \"currency\": \"KRW\"}" | jq .

echo "✅ Paperclip 온보딩 완료!"
echo "  조직: $PROJECT_NAME ($COMPANY_ID)"
echo "  예산: ${BUDGET_KRW} KRW/월"
echo ""
echo "다음 단계:"
echo "  make bootstrap PROJECT_NAME=$PROJECT_NAME PROJECT_PATH=~/projects/$PROJECT_NAME PROJECT_BUDGET_KRW=$BUDGET_KRW"