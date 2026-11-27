#!/bin/bash
# Self-Learning 크론 등록 스크립트
# 사용법: ./setup_crons.sh <project_name> <project_path>

set -e

PROJECT_NAME=${1:-MyProject}
PROJECT_PATH=${2:-~/projects/$PROJECT_NAME}

echo "⏰ Self-Learning 크론 등록: $PROJECT_NAME"

CRON_ENTRIES="
# Universal AI Platform - Self-Learning
# Background Reviewer: 6시간마다
0 */6 * * * cd $PROJECT_PATH && python3 ~/.hermes/skills/self-learning/background-reviewer/scripts/background_reviewer.py --project $PROJECT_NAME --iter 10 >> /tmp/self-learning.log 2>&1

# Vector Knowledge Index: 매일 새벽 3시
0 3 * * * cd $PROJECT_PATH && python3 ~/.hermes/skills/self-learning/vector-knowledge/scripts/vector_knowledge.py --project $PROJECT_NAME --incremental >> /tmp/self-learning.log 2>&1

# Experience Replay Cleanup: 매주 일요일 새벽 4시
0 4 * * 0 cd $PROJECT_PATH && python3 ~/.hermes/skills/self-learning/experience-replay/scripts/experience_replay.py --max-age 30 >> /tmp/self-learning.log 2>&1

# Prompt Optimizer: 매주 월요일 새벽 2시
0 2 * * 1 cd $PROJECT_PATH && python3 ~/.hermes/skills/self-learning/prompt-optimizer/scripts/prompt_optimizer.py --generations 5 >> /tmp/self-learning.log 2>&1

# Learning Loop: 매일 새벽 1시
0 1 * * * cd $PROJECT_PATH && python3 ~/.hermes/skills/self-learning/learning-loop/scripts/learning_loop.py --target $PROJECT_NAME --source-projects all >> /tmp/self-learning.log 2>&1

# Skill Workshop: 매주 일요일 새벽 5시
0 5 * * 0 cd $PROJECT_PATH && python3 ~/.hermes/skills/self-learning/skill-workshop/scripts/skill_workshop.py --sync >> /tmp/self-learning.log 2>&1
"

# 기존 crontab 백업 후 추가
current=$(crontab -l 2>/dev/null || echo "")
# 기존 self-learning 크론 제거
cleaned=$(echo "$current" | grep -v "self-learning" | grep -v "background-reviewer" | grep -v "vector-knowledge" | grep -v "experience-replay" | grep -v "prompt-optimizer" | grep -v "learning-loop" | grep -v "skill-workshop" | sed '/^$/N;/^\n$/D')

# 새 크론 추가
new_cron="$cleaned
$CRON_ENTRIES
"

echo "$new_cron" | crontab -

echo "✅ 크론 등록 완료"
crontab -l | grep -E '(bg_reviewer|vector|exp_replay|prompt|learning|skill)'