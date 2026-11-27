---
name: Config Help
description: 설정 관련 질문/도움 요청
title: "[CONFIG] "
labels: ["question", "help-wanted"]
assignees: ""
---

## ❓ 설정 관련 질문
<!-- 어떤 설정에 대해 질문하시나요? -->

## 🔧 현재 환경
- OS: [예: Ubuntu 22.04, macOS 14, WSL2]
- Docker 버전: `docker --version`
- 설치 방법: `make install` / 수동 설치 / 기타

## ❓ 구체적인 질문
<!-- 설정 중 막히는 부분이나 이해가 안 되는 부분 -->

## 🔧 시도해본 것들
<!-- 이미 시도해본 해결 방법들 -->

## 📋 에러 메시지 (있는 경우)
```
# 에러 로그 전체 붙여넣기
```

## 📋 현재 설정 (.env 일부)
```bash
# 민감정보 마스킹 후 붙여넣기
# NVIDIA_API_KEY=***
# OPENROUTER_API_KEY=***
# TELEGRAM_CHAT_ID=382773750
# PROJECT_NAME=MyProject
```

## ✅ 체크리스트
- [ ] `.env` 파일의 모든 필수 항목 입력 완료
- [ ] `make install` 실행 완료
- [ ] `make up` 실행 후 Paperclip 정상 구동 확인
- [ ] `make bootstrap` 실행 시도
- [ ] Telegram 봇 토큰 및 Chat ID 정확성 확인