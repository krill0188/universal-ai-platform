# Configuration Guide

> Universal AI Platform 상세 설정 가이드

---

## 🔧 Hermes 설정 (`~/.hermes/config.yaml`)

### 20모델 폴백체인 구조

```yaml
fallback_providers:
  # Tier 1: NVIDIA NIM (Primary - 3 keys)
  - provider: nvidia
    model: nvidia/nemotron-3-ultra-550b-a55b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${NVIDIA_API_KEY}
  - provider: nvidia
    model: nvidia/nemotron-3-ultra-550b-a55b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${HERMES_NIM_KEY_2}
  - provider: nvidia
    model: nvidia/nemotron-3-ultra-550b-a55b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${HERMES_NIM_KEY_3}

  # Tier 2: OpenRouter Free Models (3 keys × 5 models = 15 free models)
  - provider: openrouter
    model: openrouter/nvidia/nemotron-3-ultra-550b-a55b:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${OPENROUTER_API_KEY}
  - provider: openrouter
    model: openrouter/nvidia/nemotron-3-ultra-550b-a55b:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${HERMES_OR_KEY_2}
  - provider: openrouter
    model: openrouter/nvidia/nemotron-3-ultra-550b-a55b:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${HERMES_OR_KEY_3}
  - provider: openrouter
    model: thinkingmachines/inkling-small:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${OPENROUTER_API_KEY}
  - provider: openrouter
    model: qwen/qwen3.8-27b:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${HERMES_OR_KEY_2}
  - provider: openrouter
    model: google/gemma-4-31b-it:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${HERMES_OR_KEY_3}
  - provider: openrouter
    model: nvidia/nemotron-3-super-120b-a12b:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${OPENROUTER_API_KEY}
  - provider: openrouter
    model: nvidia/nemotron-3.5-lightning:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${HERMES_OR_KEY_2}
  - provider: openrouter
    model: poolside/laguna-s-2.1:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${HERMES_OR_KEY_3}
  - provider: openrouter
    model: nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${OPENROUTER_API_KEY}
  - provider: openrouter
    model: google/gemma-4-26b-a4b-it:free
    base_url: https://openrouter.ai/api/v1
    api_key: ${OPENROUTER_API_KEY}
  - provider: openrouter
    model: openrouter/free
    base_url: https://openrouter.ai/api/v1
    api_key: ${OPENROUTER_API_KEY}

  # Tier 3: NVIDIA NIM Additional Models (3 keys)
  - provider: nvidia
    model: nvidia/nemotron-3-super-120b-a12b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${NVIDIA_API_KEY}
  - provider: nvidia
    model: nvidia/nemotron-3.5-super-vl-120b-a12b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${HERMES_NIM_KEY_2}
  - provider: nvidia
    model: nvidia/nemotron-3.5-lightning-30b-a3b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${HERMES_NIM_KEY_3}
  - provider: nvidia
    model: nvidia/nemotron-3.5-embed-8b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${HERMES_NIM_KEY_3}
  - provider: nvidia
    model: nvidia/nemotron-3.5-rerank-8b
    base_url: https://integrate.api.nvidia.com/v1
    api_key: ${HERMES_NIM_KEY_2}

auxiliary:
  free_only: true
  openrouter_model: thinkingmachines/inkling-small:free

providers:
  codex-lb:
    name: codex-lb
    base_url: "http://127.0.0.1:2455/v1"
    transport: openai_chat

model:
  default: nvidia/nemotron-3-ultra-550b-a55b
  provider: nvidia
  base_url: https://integrate.api.nvidia.com/v1
  api_key: ${NVIDIA_API_KEY}
```

---

## 🤖 Telegram 봇 설정 (`~/.hermes/telegram_bots.yaml`)

```yaml
bots:
  researcher:
    token: ${TELEGRAM_RESEARCHER_BOT_TOKEN}
    username: "agent_resear_BOT"
    role: "researcher"
    purpose: "research_analysis"
    permissions: ["send_message", "receive_commands", "web_search", "paper_fetch"]
    chat_ids: ["${TELEGRAM_CHAT_ID}"]
    commands:
      - "/search <query>"
      - "/paper <arxiv_id>"
      - "/summarize <url>"
      - "/trend <topic>"

  architect:
    token: ${TELEGRAM_ARCHITECT_BOT_TOKEN}
    username: "agent_archi_bot"
    role: "architect"
    purpose: "system_design"
    permissions: ["send_message", "receive_commands", "diagram_gen", "spec_review"]
    chat_ids: ["${TELEGRAM_CHAT_ID}"]
    commands:
      - "/design <requirement>"
      - "/review <spec>"
      - "/diagram <type>"
      - "/adr <title>"

  coder:
    token: ${TELEGRAM_CODER_BOT_TOKEN}
    username: "agent_coders_BOT"
    role: "coder"
    purpose: "implementation"
    permissions: ["send_message", "receive_commands", "code_gen", "code_review", "debug"]
    chat_ids: ["${TELEGRAM_CHAT_ID}"]
    commands:
      - "/code <spec>"
      - "/review <pr_url>"
      - "/fix <error>"
      - "/refactor <file>"

  reviewer:
    token: ${TELEGRAM_REVIEWER_BOT_TOKEN}
    username: "agent_reviewe_BOT"
    role: "reviewer"
    purpose: "quality_assurance"
    permissions: ["send_message", "receive_commands", "code_review", "security_scan", "approve"]
    chat_ids: ["${TELEGRAM_CHAT_ID}"]
    commands:
      - "/review <pr_url>"
      - "/security <file>"
      - "/approve <pr_id>"
      - "/reject <pr_id> <reason>"

  tester:
    token: ${TELEGRAM_TESTER_BOT_TOKEN}
    username: "agent_testers_BOT"
    role: "tester"
    purpose: "test_validation"
    permissions: ["send_message", "receive_commands", "test_gen", "test_run", "coverage"]
    chat_ids: ["${TELEGRAM_CHAT_ID}"]
    commands:
      - "/test <spec>"
      - "/coverage <project>"
      - "/e2e <scenario>"
      - "/bench <target>"
```

---

## 🎯 Speckit 라우팅 규칙 (`~/.hermes/speckit/routing_rules.yaml`)

```yaml
routing_rules:
  coder:
    primary: "thinkingmachines/inkling-small:free"
    fallback:
      - "qwen/qwen3.8-27b:free"
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
  architect:
    primary: "google/gemma-4-31b-it:free"
    fallback:
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
      - "thinkingmachines/inkling-small:free"
  researcher:
    primary: "qwen/qwen3.8-27b:free"
    fallback:
      - "google/gemma-4-31b-it:free"
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
  orchestrator:
    primary: "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
    fallback:
      - "google/gemma-4-31b-it:free"
      - "thinkingmachines/inkling-small:free"
  planner:
    primary: "google/gemma-4-31b-it:free"
    fallback:
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
      - "qwen/qwen3.8-27b:free"
  reviewer:
    primary: "thinkingmachines/inkling-small:free"
    fallback:
      - "qwen/qwen3.8-27b:free"
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
  tester:
    primary: "thinkingmachines/inkling-small:free"
    fallback:
      - "google/gemma-4-31b-it:free"
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
  docwriter:
    primary: "thinkingmachines/inkling-small:free"
    fallback:
      - "qwen/qwen3.8-27b:free"
      - "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"
  memorykeeper:
    primary: "nvidia/nemotron-3.5-embed-8b"
    fallback:
      - "nvidia/nemotron-3.5-rerank-8b"

defaults:
  provider: openrouter
  free_only: true
```

---

## 👥 Agora 팀 설정 (`~/.hermes/agora/workers/*.json`)

```json
{
  "name": "MyProject-leader",
  "role": "leader",
  "model": "orchestrator",
  "profile_dir": "~/.hermes/profiles/MyProject-leader",
  "chat_id": "${TELEGRAM_CHAT_ID}",
  "permissions": ["delegate", "approve", "monitor", "escalate"]
}
```

(architect, developer, reviewer, tester, devops, researcher, writer도 동일 구조)

---

## 📊 Self-Learning 크론 설정

```bash
# crontab -e 에 추가
# Background Reviewer: 6시간마다
0 */6 * * * cd ~/projects/MyProject && python3 ~/.hermes/skills/self-learning/background-reviewer/scripts/background_reviewer.py --project MyProject

# Vector Knowledge Index: 매일 새벽 3시
0 3 * * * cd ~/projects/MyProject && python3 ~/.hermes/skills/self-learning/vector-knowledge/scripts/vector_knowledge.py --project MyProject --incremental

# Experience Replay Cleanup: 매주 일요일 새벽 4시
0 4 * * 0 cd ~/projects/MyProject && python3 ~/.hermes/skills/self-learning/experience-replay/scripts/experience_replay.py --max-age 30

# Prompt Optimizer: 매주 월요일 새벽 2시
0 2 * * 1 cd ~/projects/MyProject && python3 ~/.hermes/skills/self-learning/prompt-optimizer/scripts/prompt_optimizer.py --generations 5

# Learning Loop: 매일 새벽 1시
0 1 * * * cd ~/projects/MyProject && python3 ~/.hermes/skills/self-learning/learning-loop/scripts/learning_loop.py --target MyProject

# Skill Workshop: 매주 일요일 새벽 5시
0 5 * * 0 cd ~/projects/MyProject && python3 ~/.hermes/skills/self-learning/skill-workshop/scripts/skill_workshop.py --sync
```

---

## 🔑 환경변수 우선순위

1. **시스템 환경변수** (가장 높음)
2. **`.env` 파일** (프로젝트 루트)
3. **`~/.hermes/config.yaml` 내 `${VAR}` 치환**
4. **템플릿 기본값** (가장 낮음)

---

## 🔄 설정 변경 후 적용

```bash
# Hermes 설정 변경 후
make daemon-stop && make daemon-start

# 크론 변경 후
make setup-crons

# 템플릿 재렌더링 (프로젝트별)
cd ~/projects/MyProject && python3 scripts/bootstrap.py --project MyProject --path ~/projects/MyProject --desc "Updated" --budget 20000
```