#!/bin/bash
# 데몬 중지 스크립트

set -e

echo "🛑 Stopping daemons..."

# Paperclip 게이트웨이 데몬 중지
pkill -f "telegram_paperclip_gateway.py" && echo "✅ Paperclip gateway daemon stopped" || echo "⚠️ No running gateway daemon"

# Docker 컨테이너 중지 (선택적)
read -p "Stop Docker containers too? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    docker-compose down
    echo "✅ Docker containers stopped"
fi

echo "✅ All daemons stopped"