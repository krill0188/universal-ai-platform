#!/usr/bin/env python3
"""
Phase Transition Controller
Checks task completion and requests next phase approval via Paperclip.
"""

import sys
sys.path.insert(0, '/Users/amaster/.hermes/lib')
sys.path.insert(0, '/Users/amaster/projectm/Q250-V3-Opti/.hermes/governance')

from platform_integrator import PlatformIntegrator
import json

integrator = PlatformIntegrator()

# Phase 1 tasks (T-01 ~ T-10)
PHASE_1_TASKS = ["T-01", "T-02", "T-03", "T-04", "T-05", "T-06", "T-07", "T-08", "T-09", "T-10"]

# Phase 2 tasks (T-11 ~ T-20)
PHASE_2_TASKS = ["T-11", "T-12", "T-13", "T-14", "T-15", "T-16", "T-17", "T-18", "T-19", "T-20"]

# Phase 3 tasks (T-21 ~ T-30)
PHASE_3_TASKS = ["T-21", "T-22", "T-23", "T-24", "T-25", "T-26", "T-27", "T-28", "T-29", "T-30"]

# Phase 4 tasks (T-41 ~ T-47) - from tasks.md
PHASE_4_TASKS = ["T-41", "T-42", "T-43", "T-44", "T-45", "T-46", "T-47"]

# Phase 5 tasks (T-61 ~ T-73) - from tasks.md (includes T-71, T-72, T-73 marked as 신규)
PHASE_5_TASKS = ["T-61", "T-62", "T-63", "T-64", "T-65", "T-66", "T-67", "T-68", "T-69", "T-70", "T-71", "T-72", "T-73"]

# Phase 6 tasks (T-74 ~ T-85) - 위험/안전
PHASE_6_TASKS = ["T-74", "T-75", "T-76", "T-77", "T-78", "T-79", "T-80", "T-81", "T-82", "T-83", "T-84", "T-85"]

# Phase 7 tasks (T-86 ~ T-106) - 통합/검증 (includes T-89, T-90, T-91, T-92, T-93, T-94, T-95, T-96, T-97, T-98, T-99, T-100, T-101, T-102, T-103, T-104, T-105, T-106)
PHASE_7_TASKS = ["T-86", "T-87", "T-88", "T-89", "T-90", "T-91", "T-92", "T-93", "T-94", "T-95", "T-96", "T-97", "T-98", "T-99", "T-100", "T-101", "T-102", "T-103", "T-104", "T-105", "T-106"]

# Phase 8 tasks (T-81 ~ T-86) - 실시간 충돌 회피 (APF+VO)
PHASE_8_TASKS = ["T-81", "T-82", "T-83", "T-84", "T-85", "T-86"]

PHASES = {
    1: {"name": "기반 인프라", "tasks": PHASE_1_TASKS, "budget_krw": 5000},
    2: {"name": "음성인식 파이프라인", "tasks": PHASE_2_TASKS, "budget_krw": 8000},
    3: {"name": "Non-GPS 융합", "tasks": PHASE_3_TASKS, "budget_krw": 10000},
    4: {"name": "다이브 어택 시스템", "tasks": PHASE_4_TASKS, "budget_krw": 8000},
    5: {"name": "기만 엔진", "tasks": PHASE_5_TASKS, "budget_krw": 10000},
    6: {"name": "위험/안전", "tasks": PHASE_6_TASKS, "budget_krw": 8000},
    7: {"name": "통합/검증", "tasks": PHASE_7_TASKS, "budget_krw": 15000},
    8: {"name": "충돌 회피 (APF+VO)", "tasks": PHASE_8_TASKS, "budget_krw": 10000},
}

def check_phase_completion(project_name: str, phase: int) -> dict:
    """Check if all tasks in a phase are completed."""
    phase_info = PHASES.get(phase)
    if not phase_info:
        return {"error": f"Unknown phase {phase}"}
    
    status = integrator.get_task_status(project_name, "")
    executions = status.get("executions", [])
    
    completed_tasks = set()
    for exec_data in executions:
        if exec_data.get("status") in ["completed", "done"]:
            completed_tasks.add(exec_data.get("task_id"))
    
    required = set(phase_info["tasks"])
    done = required & completed_tasks
    remaining = required - completed_tasks
    
    return {
        "phase": phase,
        "phase_name": phase_info["name"],
        "total_tasks": len(required),
        "completed": len(done),
        "completed_tasks": sorted(list(done)),
        "remaining_tasks": sorted(list(remaining)),
        "is_complete": len(remaining) == 0,
        "progress_pct": round(len(done) / len(required) * 100, 1) if required else 100,
    }

def request_phase_approval(project_name: str, phase: int) -> dict:
    """Request approval for next phase."""
    phase_info = PHASES.get(phase + 1)
    if not phase_info:
        return {"error": f"No next phase after {phase}"}
    
    result = integrator.request_budget_approval(
        project_name,
        phase_info["budget_krw"] * 100,  # Convert to cents
        f"Phase {phase + 1}: {phase_info['name']}",
        f"승인 요청: Phase {phase} 완료 후 Phase {phase + 1} ({phase_info['name']}) 진입\n태스크: {', '.join(phase_info['tasks'])}"
    )
    return result

def main():
    if len(sys.argv) < 3:
        print("Usage: python phase_control.py <project_name> <command> [phase]")
        print("Commands: check, request-approval, status")
        sys.exit(1)
    
    project = sys.argv[1]
    cmd = sys.argv[2]
    phase = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    
    if cmd == "check":
        result = check_phase_completion(project, phase)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif cmd == "request-approval":
        result = request_phase_approval(project, phase)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif cmd == "status":
        # Check all phases
        for p in range(1, 9):
            result = check_phase_completion(project, p)
            print(f"Phase {p} ({result.get('phase_name', '')}): {result.get('completed', 0)}/{result.get('total_tasks', 0)} ({result.get('progress_pct', 0)}%)")
            if result.get('remaining_tasks'):
                print(f"  Remaining: {', '.join(result['remaining_tasks'])}")
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)

if __name__ == "__main__":
    main()