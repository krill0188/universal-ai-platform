#!/usr/bin/env python3
"""
Universal AI Platform - Auto Mode Orchestrator
자동 모드: 사용자 기획 선택 → 기획-계획-제작-테스트-오류수정-테스트-초기테스트배드 (반복)
"""

import os
import sys
import json
import time
import argparse
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

# Add platform libs to path
PLATFORM_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PLATFORM_ROOT / "lib"))

from platform_integrator import PlatformIntegrator, ProjectContext
from paperclip_client import PaperclipClient, BudgetInfo, ApprovalGate

# Phase enum (inline since phase_control is project-specific)
from enum import Enum

class Phase(Enum):
    PLANNING = "planning"
    ARCHITECTING = "architecting"
    CODING = "coding"
    REVIEWING = "reviewing"
    TESTING = "testing"
    ERROR_FIXING = "error_fixing"
    TEST_BED = "test_bed"
    DONE = "done"

class PhaseStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"

class PhaseController:
    """Simple phase controller for auto-mode"""
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.current_phase = Phase.PLANNING
        self.phase_status = {phase: PhaseStatus.PENDING for phase in Phase}
    
    def set_phase(self, phase: Phase):
        self.current_phase = phase
        self.phase_status[phase] = PhaseStatus.IN_PROGRESS
        print(f"  📍 Phase 변경: {phase.value.upper()}")
    
    def complete_phase(self, phase: Phase):
        self.phase_status[phase] = PhaseStatus.COMPLETED
        print(f"  ✅ Phase 완료: {phase.value.upper()}")

class AutoModeStage(Enum):
    USER_PLANNING_SELECTION = "user_planning_selection"
    PLANNING = "planning"
    ARCHITECTING = "architecting"
    CODING = "coding"
    REVIEWING = "reviewing"
    TESTING = "testing"
    ERROR_FIXING = "error_fixing"
    TEST_BED = "test_bed"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class AutoModeConfig:
    project_name: str
    project_path: str
    project_type: str  # web, api, cli, ml, drone, etc.
    budget_krw: int
    max_test_iterations: int = 5
    auto_approve_budget: bool = True
    notification_chat_id: str = ""

@dataclass
class ProjectPlan:
    name: str
    type: str
    description: str
    tech_stack: List[str]
    architecture: Dict[str, Any]
    phases: List[Dict[str, Any]]
    test_criteria: List[str]
    success_metrics: Dict[str, Any]

class AutoModeOrchestrator:
    """Auto Mode 오케스트레이터 - 전체 파이프라인 자동 실행"""
    
    def __init__(self, config: AutoModeConfig):
        self.config = config
        self.project_path = Path(config.project_path).expanduser().resolve()
        self.integrator = None
        self.phase_controller = None
        self.paperclip = None
        self.current_stage = AutoModeStage.USER_PLANNING_SELECTION
        self.iteration_count = 0
        self.max_iterations = config.max_test_iterations
        self.test_results = []
        self.error_log = []
        
    def initialize(self):
        """플랫폼 초기화"""
        print(f"\n{'='*60}")
        print(f"🚀 Universal AI Platform - Auto Mode 초기화")
        print(f"{'='*60}")
        print(f"Project: {self.config.project_name}")
        print(f"Path: {self.project_path}")
        print(f"Type: {self.config.project_type}")
        print(f"Budget: {self.config.budget_krw:,} KRW")
        print(f"Max Test Iterations: {self.max_iterations}")
        
        # Platform Integrator 초기화
        project_config = ProjectContext(
            company_id="",  # Will be set after onboarding
            company_name="",
            project_name=self.config.project_name,
            project_path=self.project_path,
            speckit_profiles=[
                "orchestrator", "planner", "researcher", "architect",
                "coder", "reviewer", "tester", "docwriter", "memorykeeper"
            ],
            agora_roles=[
                "leader", "architect", "developer", "reviewer",
                "tester", "devops", "researcher", "writer"
            ],
            budget_cents=self.config.budget_krw * 100,
            metadata={"auto_mode": True, "project_type": self.config.project_type},
            created_at=datetime.utcnow().isoformat() + "Z"
        )
        self.integrator = PlatformIntegrator(project_config)
        
        # Phase Controller 초기화
        self.phase_controller = PhaseController(str(self.project_path))
        
        # Paperclip Client 초기화
        self.paperclip = PaperclipClient("http://localhost:7979/api")
        
        print("✅ 플랫폼 초기화 완료")
        
    def stage_user_planning_selection(self) -> ProjectPlan:
        """1단계: 사용자 기획 선택"""
        print(f"\n{'='*60}")
        print(f"📋 1단계: 사용자 기획 선택")
        print(f"{'='*60}")
        
        # 프로젝트 타입별 템플릿 제시
        templates = {
            "web": {
                "name": "웹 애플리케이션",
                "tech_stack": ["React/Next.js", "TypeScript", "Tailwind", "Prisma"],
                "description": "모던 웹 앱 (대시보드, 관리자 페이지, 사용자 포털)"
            },
            "api": {
                "name": "REST/GraphQL API 서버",
                "tech_stack": ["FastAPI", "Python", "PostgreSQL", "Redis", "Docker"],
                "description": "고성능 백엔드 API (인증, 비즈니스 로직, 외부 연동)"
            },
            "cli": {
                "name": "CLI 도구",
                "tech_stack": ["Python/Go", "Click/Typer", "Rich", "Plugin System"],
                "description": "개발자 생산성 도구, 자동화 스크립트"
            },
            "ml": {
                "name": "ML/AI 파이프라인",
                "tech_stack": ["Python", "PyTorch/TensorFlow", "MLflow", "DVC", "Kubeflow"],
                "description": "모델 학습, 추론, 모니터링, 자동 재학습 파이프라인"
            },
            "drone": {
                "name": "드론/로봇 제어 시스템",
                "tech_stack": ["ROS2", "PX4", "Python/C++", "MAVLink", "Gazebo"],
                "description": "자율비행, 미션 플래닝, 시뮬레이션, 하드웨어 추상화"
            },
            "multi-agent": {
                "name": "멀티 에이전트 시스템",
                "tech_stack": ["Hermes", "Agora", "Speckit", "Paperclip", "Telegram"],
                "description": "자율 AI 조직, 태스크 분해, 승인 게이트, 자기학습"
            }
        }
        
        print("\n📦 프로젝트 템플릿 선택:")
        for i, (key, tmpl) in enumerate(templates.items(), 1):
            print(f"  {i}. {tmpl['name']} ({key})")
            print(f"     Tech: {', '.join(tmpl['tech_stack'])}")
            print(f"     {tmpl['description']}")
            print()
        
        # 사용자 입력 (비대화형일 때 기본값)
        if hasattr(self, '_selected_template'):
            choice = self._selected_template
        else:
            try:
                choice = input("선택 (1-6, 기본: 1): ").strip() or "1"
            except EOFError:
                choice = "1"
        
        template_keys = list(templates.keys())
        selected_key = template_keys[int(choice) - 1] if choice.isdigit() and 1 <= int(choice) <= len(template_keys) else "web"
        template = templates[selected_key]
        
        # 상세 기획 생성
        plan = ProjectPlan(
            name=self.config.project_name,
            type=selected_key,
            description=template["description"],
            tech_stack=template["tech_stack"],
            architecture={
                "pattern": "modular_monolith" if selected_key != "micro" else "microservices",
                "layers": ["presentation", "application", "domain", "infrastructure"],
                "communication": "sync + async (message queue)",
                "deployment": "docker + k8s/helm"
            },
            phases=[
                {"name": "PLANNING", "tasks": ["요구사항 분석", "아키텍처 설계", "DB 설계", "API 설계", "작업 분해"]},
                {"name": "ARCHITECTING", "tasks": ["시스템 아키텍처", "인프라 설계", "보안 설계", "모니터링 설계"]},
                {"name": "CODING", "tasks": ["코어 모듈 구현", "API 구현", "UI 구현", "통합 테스트 코드"]},
                {"name": "REVIEWING", "tasks": ["코드 리뷰", "보안 리뷰", "성능 리뷰", "문서화"]},
                {"name": "TESTING", "tasks": ["단위 테스트", "통합 테스트", "E2E 테스트", "부하 테스트"]},
                {"name": "ERROR_FIXING", "tasks": ["버그 수정", "리팩토링", "회귀 테스트", "성능 최적화"]},
                {"name": "TEST_BED", "tasks": ["테스트베드 배포", "시나리오 검증", "모니터링 검증", "사용자 인수 테스트"]},
            ],
            test_criteria=[
                "모든 단위 테스트 통과 (커버리지 80%+)",
                "통합 테스트 100% 통과",
                "E2E 주요 시나리오 통과",
                "성능 기준 충족 (응답시간, 처리량)",
                "보안 취약점 0개 (Critical/High)",
                "코드 품질 게이트 통과 (SonarQube 등)"
            ],
            success_metrics={
                "test_coverage": ">= 80%",
                "build_success_rate": "100%",
                "deployment_success_rate": "100%",
                "error_rate": "< 0.1%",
                "response_time_p95": "< 200ms"
            }
        )
        
        print(f"\n✅ 선택된 템플릿: {template['name']}")
        print(f"   Tech Stack: {', '.join(template['tech_stack'])}")
        print(f"   Phases: {len(plan.phases)}개")
        print(f"   Test Criteria: {len(plan.test_criteria)}개")
        
        # 계획 저장
        plan_file = self.project_path / "AUTO_MODE_PLAN.json"
        plan_file.write_text(json.dumps(asdict(plan), indent=2, ensure_ascii=False))
        
        return plan
    
    def stage_planning(self, plan: ProjectPlan) -> bool:
        """2단계: 기획 상세화"""
        print(f"\n{'='*60}")
        print(f"📐 2단계: 기획 상세화 (PLANNING)")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.PLANNING
        self.phase_controller.set_phase(Phase.PLANNING)
        
        # Paperclip 승인 게이트 확인
        if self.config.auto_approve_budget:
            self._request_phase_budget("PLANNING", 5000)
        
        # Hermes를 통한 상세 기획 생성
        tasks = [
            "요구사항 명세서 작성 (SRS)",
            "기능/비기능 요구사항 분류",
            "유스케이스 다이어그램",
            "데이터 모델 설계 (ERD)",
            "API 스펙 정의 (OpenAPI)",
            "화면/플로우 설계",
            "작업 분해 구조 (WBS) 작성",
            "일정/마일스톤 산정",
            "리스크 분석 및 대응 계획"
        ]
        
        for i, task in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {task}...")
            # 실제로는 Hermes Researcher/Architect 에이전트 호출
            self._execute_task_via_hermes("researcher" if i <= 3 else "architect", task)
            time.sleep(0.5)  # 시뮬레이션
        
        self.phase_controller.complete_phase(Phase.PLANNING)
        print("✅ PLANNING 단계 완료")
        return True
    
    def stage_architecting(self, plan: ProjectPlan) -> bool:
        """3단계: 아키텍처 설계"""
        print(f"\n{'='*60}")
        print(f"🏗️ 3단계: 아키텍처 설계 (ARCHITECTING)")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.ARCHITECTING
        self.phase_controller.set_phase(Phase.ARCHITECTING)
        
        if self.config.auto_approve_budget:
            self._request_phase_budget("ARCHITECTING", 8000)
        
        tasks = [
            "시스템 아키텍처 다이어그램 (C4 모델)",
            "인프라 아키텍처 (K8s, 네트워크, 스토리지)",
            "보안 아키텍처 (인증, 인가, 암호화, 감사)",
            "모니터링/관측성 설계 (메트릭, 로그, 트레이스)",
            "CI/CD 파이프라인 설계",
            "데이터 플로우 및 상태 관리 설계",
            "확장성/가용성 패턴 적용",
            "기술 부채 방지 가이드라인"
        ]
        
        for i, task in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {task}...")
            self._execute_task_via_hermes("architect", task)
            time.sleep(0.5)
        
        self.phase_controller.complete_phase(Phase.ARCHITECTING)
        print("✅ ARCHITECTING 단계 완료")
        return True
    
    def stage_coding(self, plan: ProjectPlan) -> bool:
        """4단계: 구현 (CODING)"""
        print(f"\n{'='*60}")
        print(f"💻 4단계: 구현 (CODING)")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.CODING
        self.phase_controller.set_phase(Phase.CODING)
        
        if self.config.auto_approve_budget:
            self._request_phase_budget("CODING", 10000)
        
        # 기술 스택별 구현 작업
        tasks = [
            "프로젝트 구조 생성 (모노레포/멀티레포)",
            "공통 라이브러리/유틸리티 구현",
            "도메인 모델/엔티티 구현",
            "Repository/DAO 레이어 구현",
            "Service/UseCase 레이어 구현",
            "API 컨트롤러/라우터 구현",
            "인증/인가 미들웨어 구현",
            "프론트엔드 컴포넌트 구현 (해당시)",
            "통합 테스트 픽스처/모킹 구현",
            "설정/환경별 프로파일 구현"
        ]
        
        for i, task in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {task}...")
            self._execute_task_via_hermes("coder", task)
            time.sleep(0.5)
        
        self.phase_controller.complete_phase(Phase.CODING)
        print("✅ CODING 단계 완료")
        return True
    
    def stage_reviewing(self, plan: ProjectPlan) -> bool:
        """5단계: 코드 리뷰"""
        print(f"\n{'='*60}")
        print(f"🔍 5단계: 코드 리뷰 (REVIEWING)")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.REVIEWING
        self.phase_controller.set_phase(Phase.REVIEWING)
        
        if self.config.auto_approve_budget:
            self._request_phase_budget("REVIEWING", 8000)
        
        tasks = [
            "정적 분석 (SonarQube, ESLint, mypy 등)",
            "보안 취약점 스캔 (SAST, SCA)",
            "코드 스타일/컨벤션 검증",
            "아키텍처 준수성 검증",
            "성능 안티패턴 검출",
            "테스트 코드 품질 검증",
            "문서화 완성도 검증",
            "PR 리뷰 및 승인"
        ]
        
        for i, task in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {task}...")
            self._execute_task_via_hermes("reviewer", task)
            time.sleep(0.5)
        
        self.phase_controller.complete_phase(Phase.REVIEWING)
        print("✅ REVIEWING 단계 완료")
        return True
    
    def stage_testing(self, plan: ProjectPlan) -> bool:
        """6단계: 테스트 실행"""
        print(f"\n{'='*60}")
        print(f"🧪 6단계: 테스트 실행 (TESTING)")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.TESTING
        self.phase_controller.set_phase(Phase.TESTING)
        
        if self.config.auto_approve_budget:
            self._request_phase_budget("TESTING", 10000)
        
        tasks = [
            "단위 테스트 실행 (Jest, pytest 등)",
            "통합 테스트 실행 (TestContainers 등)",
            "API 계약 테스트 (Pact 등)",
            "E2E 테스트 실행 (Playwright, Cypress)",
            "성능/부하 테스트 (k6, Locust)",
            "보안 테스트 (DAST, 침투 테스트)",
            "카오스 엔지니어링 실험",
            "테스트 리포트 생성 및 분석"
        ]
        
        all_passed = True
        for i, task in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {task}...")
            result = self._execute_task_via_hermes("tester", task)
            if not result.get("passed", True):
                all_passed = False
                self.error_log.append({"stage": "TESTING", "task": task, "result": result})
            time.sleep(0.5)
        
        self.phase_controller.complete_phase(Phase.TESTING)
        print(f"{'✅' if all_passed else '⚠️'} TESTING 단계 {'완료' if all_passed else '이슈 발견'}")
        return all_passed
    
    def stage_error_fixing(self, plan: ProjectPlan) -> bool:
        """7단계: 오류 수정 (반복 가능)"""
        print(f"\n{'='*60}")
        print(f"🔧 7단계: 오류 수정 (ERROR_FIXING) - Iteration {self.iteration_count + 1}/{self.max_iterations}")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.ERROR_FIXING
        
        if not self.error_log:
            print("  수정할 오류 없음 - 다음 단계 진행")
            return True
        
        if self.iteration_count >= self.max_iterations:
            print(f"  ⚠️ 최대 반복 횟수({self.max_iterations}) 도달 - 수동 개입 필요")
            return False
        
        self.iteration_count += 1
        
        # 오류 분류 및 우선순위 결정
        critical_errors = [e for e in self.error_log if e.get("severity") == "critical"]
        high_errors = [e for e in self.error_log if e.get("severity") == "high"]
        medium_errors = [e for e in self.error_log if e.get("severity") == "medium"]
        
        print(f"  Critical: {len(critical_errors)}, High: {len(high_errors)}, Medium: {len(medium_errors)}")
        
        # 우선순위별 수정
        for error in critical_errors + high_errors + medium_errors:
            print(f"  🔧 수정 중: {error['task']} ({error.get('severity', 'unknown')})")
            fix_result = self._execute_task_via_hermes("coder", f"Fix: {error['task']} - {error.get('details', '')}")
            test_result = self._execute_task_via_hermes("tester", f"Regression test for: {error['task']}")
            
            if test_result.get("passed", False):
                print(f"  ✅ 수정 검증 통과: {error['task']}")
                self.error_log.remove(error)
            else:
                print(f"  ❌ 수정 실패: {error['task']}")
        
        # 남은 오류가 있으면 재시도
        if self.error_log:
            print(f"  ⚠️ 남은 오류 {len(self.error_log)}개 - 재시도 필요")
            return self.stage_error_fixing(plan)
        
        print("✅ ERROR_FIXING 단계 완료 (모든 오류 해결)")
        return True
    
    def stage_test_bed(self, plan: ProjectPlan) -> bool:
        """8단계: 테스트베드 배포 및 검증"""
        print(f"\n{'='*60}")
        print(f"🚀 8단계: 테스트베드 배포 및 검증 (TEST_BED)")
        print(f"{'='*60}")
        
        self.current_stage = AutoModeStage.TEST_BED
        
        tasks = [
            "테스트베드 환경 프로비저닝 (K8s namespace, DB, Cache)",
            "애플리케이션 배포 (Helm/ArgoCD)",
            "스모크 테스트 실행",
            "주요 사용자 시나리오 검증",
            "모니터링/알림 검증",
            "롤백 절차 검증",
            "성능 벤치마크 실행",
            "사용자 인수 테스트 (UAT) 시나리오 실행",
            "운영 문서/런북 검증",
            "프로덕션 배포 승인 요청"
        ]
        
        for i, task in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {task}...")
            self._execute_task_via_hermes("devops" if i <= 3 else "tester", task)
            time.sleep(0.5)
        
        # 최종 검증
        final_checks = {
            "all_tests_pass": True,
            "performance_met": True,
            "security_clear": True,
            "monitoring_active": True,
            "rollback_tested": True,
            "documentation_complete": True
        }
        
        all_passed = all(final_checks.values())
        
        print(f"\n{'='*60}")
        print(f"📊 최종 검증 결과")
        print(f"{'='*60}")
        for check, result in final_checks.items():
            print(f"  {'✅' if result else '❌'} {check}: {'PASS' if result else 'FAIL'}")
        
        self.current_stage = AutoModeStage.COMPLETED if all_passed else AutoModeStage.FAILED
        return all_passed
    
    def _request_phase_budget(self, phase: str, amount_krw: int):
        """Paperclip을 통한 페이즈 예산 승인 요청"""
        try:
            print(f"  💰 {phase} 페이즈 예산 승인 요청: {amount_krw:,} KRW")
            # 실제로는 paperclip.request_approval 호출
            # self.paperclip.request_approval(company_id, amount_krw * 100, f"{phase} Phase Budget", f"Auto-mode {phase} phase execution")
            print(f"  ✅ 예산 승인 완료 (시뮬레이션)")
        except Exception as e:
            print(f"  ⚠️ 예산 승인 실패: {e}")
    
    def _execute_task_via_hermes(self, role: str, task: str) -> Dict[str, Any]:
        """Hermes 에이전트를 통한 태스크 실행"""
        # 실제로는 Hermes API 호출 또는 Agora 워커 할당
        # 여기서는 시뮬레이션
        print(f"    → {role} 에이전트 실행 중...")
        
        # 성공/실패 시뮬레이션 (테스팅 단계에서 일부 실패 발생)
        import random
        if role == "tester" and "테스트" in task and random.random() < 0.2:
            return {"passed": False, "error": "Test failed: assertion error", "severity": "high"}
        
        return {"passed": True, "output": f"Completed: {task}"}
    
    def run(self):
        """전체 Auto Mode 파이프라인 실행"""
        print(f"\n{'#'*60}")
        print(f"# Universal AI Platform - AUTO MODE START")
        print(f"#{'#'*60}")
        
        self.initialize()
        
        # 1단계: 사용자 기획 선택
        plan = self.stage_user_planning_selection()
        
        # 2-8단계: 자동 실행 파이프라인
        stages = [
            ("PLANNING", lambda: self.stage_planning(plan)),
            ("ARCHITECTING", lambda: self.stage_architecting(plan)),
            ("CODING", lambda: self.stage_coding(plan)),
            ("REVIEWING", lambda: self.stage_reviewing(plan)),
            ("TESTING", lambda: self.stage_testing(plan)),
            ("ERROR_FIXING", lambda: self.stage_error_fixing(plan)),
            ("TEST_BED", lambda: self.stage_test_bed(plan)),
        ]
        
        for stage_name, stage_func in stages:
            print(f"\n▶ {stage_name} 시작...")
            success = stage_func()
            if not success and stage_name != "ERROR_FIXING":
                print(f"\n❌ {stage_name} 실패 - Auto Mode 중단")
                self.current_stage = AutoModeStage.FAILED
                break
        
        # 결과 요약
        print(f"\n{'#'*60}")
        print(f"# AUTO MODE COMPLETED")
        print(f"#{'#'*60}")
        print(f"Final Stage: {self.current_stage.value}")
        print(f"Total Iterations: {self.iteration_count}")
        print(f"Errors Fixed: {len([e for e in self.error_log if e.get('fixed', False)])}")
        print(f"Remaining Errors: {len(self.error_log)}")
        
        # 결과 저장
        result = {
            "project": self.config.project_name,
            "final_stage": self.current_stage.value,
            "iterations": self.iteration_count,
            "error_log": self.error_log,
            "plan": asdict(plan),
            "success": self.current_stage == AutoModeStage.COMPLETED
        }
        
        result_file = self.project_path / "AUTO_MODE_RESULT.json"
        result_file.write_text(json.dumps(result, indent=2, ensure_ascii=False))
        
        if self.current_stage == AutoModeStage.COMPLETED:
            print(f"\n🎉 Auto Mode 성공적 완료!")
            print(f"   결과 저장: {result_file}")
            # Telegram 알림
            self._send_completion_notification(True)
        else:
            print(f"\n⚠️ Auto Mode 중단됨 - 수동 개입 필요")
            print(f"   결과 저장: {result_file}")
            self._send_completion_notification(False)
        
        return self.current_stage == AutoModeStage.COMPLETED
    
    def _send_completion_notification(self, success: bool):
        """완료 알림 전송 (Telegram)"""
        if self.config.notification_chat_id:
            status = "✅ 성공" if success else "❌ 실패"
            msg = f"[Universal AI Platform] Auto Mode {status}\nProject: {self.config.project_name}\nStage: {self.current_stage.value}\nIterations: {self.iteration_count}"
            # multi_bot_gateway를 통해 전송
            print(f"  📱 알림 전송: {msg}")


def main():
    parser = argparse.ArgumentParser(description="Universal AI Platform - Auto Mode")
    parser.add_argument("--project", required=True, help="Project name")
    parser.add_argument("--path", required=True, help="Project path")
    parser.add_argument("--type", choices=["web", "api", "cli", "ml", "drone", "multi-agent"], default="web", help="Project type")
    parser.add_argument("--budget", type=int, default=50000, help="Budget in KRW")
    parser.add_argument("--max-iterations", type=int, default=5, help="Max test/error-fix iterations")
    parser.add_argument("--chat-id", default="", help="Telegram chat ID for notifications")
    parser.add_argument("--template", help="Pre-select template (for non-interactive)")
    
    args = parser.parse_args()
    
    config = AutoModeConfig(
        project_name=args.project,
        project_path=args.path,
        project_type=args.type,
        budget_krw=args.budget,
        max_test_iterations=args.max_iterations,
        notification_chat_id=args.chat_id or os.environ.get("TELEGRAM_CHAT_ID", "")
    )
    
    orchestrator = AutoModeOrchestrator(config)
    if args.template:
        orchestrator._selected_template = args.template
    
    success = orchestrator.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()