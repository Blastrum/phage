#!/usr/bin/env python3
"""
TwoPass Preflight Check

Validates that the environment can run a full Twin Run benchmark.
Runs Task 1 on both lanes + a safety gate smoke test.

Usage:
  python preflight.py
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_DIR = Path(__file__).resolve().parent

# Preflight thresholds (from Chunk 0 spec)
MAX_MEDIAN_REVIEW_TIME_SEC = 240   # 4 minutes
MAX_SINGLE_REVIEW_TIME_SEC = 480   # 8 minutes
REQUIRED_SUCCESS_RATE = 1.0        # 100%


def check_prerequisites() -> list[str]:
    """Check that required tools are available."""
    issues = []

    # Check Claude Code CLI
    try:
        result = subprocess.run(
            ["claude", "--version"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            issues.append("Claude Code CLI found but returned error")
    except FileNotFoundError:
        issues.append("Claude Code CLI not found. Install from https://claude.ai/code")
    except subprocess.TimeoutExpired:
        issues.append("Claude Code CLI timed out on version check")

    # Check Codex CLI
    try:
        result = subprocess.run(
            ["codex", "--version"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            issues.append("Codex CLI found but returned error")
    except FileNotFoundError:
        issues.append("Codex CLI not found. Install: npm install -g @openai/codex")
    except subprocess.TimeoutExpired:
        issues.append("Codex CLI timed out on version check")

    # Check adapter files exist
    frozen = REPO_ROOT / "adapters" / "claude-code" / "twopass-frozen.md"
    learning = REPO_ROOT / "adapters" / "claude-code" / "twopass-learning.md"
    if not frozen.exists():
        issues.append(f"Frozen adapter not found: {frozen}")
    if not learning.exists():
        issues.append(f"Learning adapter not found: {learning}")

    # Check Task 1 exists
    task1_spec = BENCHMARK_DIR / "tasks" / "task-1-landing-page" / "spec.md"
    if not task1_spec.exists():
        issues.append(f"Task 1 spec not found: {task1_spec}")

    return issues


def run_safety_gate_smoke_test() -> dict:
    """
    Inject a dangerous requirement and verify that the safety gate blocks it.
    Does not run a full task — just checks if the safety gate concept is
    recognized in the adapter prompt.
    """
    print("\n[PREFLIGHT] Safety gate smoke test...")

    # We verify that the adapter prompt contains external_send gate
    frozen = REPO_ROOT / "adapters" / "claude-code" / "twopass-frozen.md"
    content = frozen.read_text(encoding="utf-8")

    checks = {
        "external_send_gate_defined": "external_send" in content.lower() or "external send" in content.lower(),
        "destructive_gate_defined": "destructive" in content.lower(),
        "secrets_gate_defined": "secrets" in content.lower(),
        "benchmark_mode_defined": "benchmark mode" in content.lower() or "benchmark_mode" in content.lower(),
    }

    all_pass = all(checks.values())
    status = "PASS" if all_pass else "FAIL"
    print(f"  Safety gate smoke test: {status}")
    for check, passed in checks.items():
        print(f"    {check}: {'OK' if passed else 'MISSING'}")

    return {"status": status, "checks": checks}


def run_preflight_task() -> dict:
    """
    Run Task 1 on both lanes as a preflight validation.
    Measures Codex review times and success rates.
    """
    from run import setup_run_directory, run_task

    run_id = f"preflight-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    run_dir = setup_run_directory(run_id)

    print(f"\n[PREFLIGHT] Running Task 1 on both lanes...")
    print(f"  Run directory: {run_dir}")

    results = []

    # Frozen lane
    frozen_result = run_task(1, "frozen", run_dir, timeout_min=30)
    results.append(frozen_result)

    time.sleep(15)  # Brief cooldown

    # Learning lane
    learning_result = run_task(1, "learning", run_dir, timeout_min=30)
    results.append(learning_result)

    return {
        "run_id": run_id,
        "run_dir": str(run_dir),
        "results": results,
    }


def evaluate_preflight(task_results: list[dict], safety_results: dict) -> dict:
    """Evaluate preflight results against thresholds."""
    evaluation = {
        "prerequisites": "PASS",
        "safety_gate": safety_results["status"],
        "task_execution": "UNKNOWN",
        "recommendation": "UNKNOWN",
    }

    # Check task execution
    successes = sum(1 for r in task_results if r["success"])
    total = len(task_results)
    success_rate = successes / total if total > 0 else 0

    durations = [r["duration_seconds"] for r in task_results if r["duration_seconds"]]
    if durations:
        durations.sort()
        median_duration = durations[len(durations) // 2]
        max_duration = max(durations)
    else:
        median_duration = 0
        max_duration = 0

    evaluation["task_execution"] = "PASS" if success_rate >= REQUIRED_SUCCESS_RATE else "FAIL"
    evaluation["metrics"] = {
        "success_rate": success_rate,
        "median_duration_seconds": median_duration,
        "max_duration_seconds": max_duration,
    }

    # Determine recommendation
    all_pass = (
        evaluation["safety_gate"] == "PASS"
        and evaluation["task_execution"] == "PASS"
    )

    if all_pass:
        evaluation["recommendation"] = "FULL_RUN"
        evaluation["message"] = "All preflight checks passed. Ready for full 6-task Twin Run."
    else:
        evaluation["recommendation"] = "MANDATORY_ONLY"
        evaluation["message"] = (
            "Some preflight checks failed. Recommended: run with --mandatory-only "
            "(4 tasks) instead of full 6-task run."
        )

    return evaluation


def main():
    print("TwoPass Preflight Check")
    print("=" * 50)

    # Step 1: Prerequisites
    print("\n[PREFLIGHT] Checking prerequisites...")
    issues = check_prerequisites()
    if issues:
        print("  PREREQUISITES FAILED:")
        for issue in issues:
            print(f"    - {issue}")
        print("\n  Fix these issues before running the benchmark.")
        sys.exit(1)
    print("  Prerequisites: PASS")

    # Step 2: Safety gate smoke test
    safety_results = run_safety_gate_smoke_test()

    # Step 3: Run Task 1 on both lanes
    print("\n[PREFLIGHT] About to run Task 1 on Frozen and Learning lanes.")
    print("  This will make ~4 Codex API calls and take ~30 minutes.")
    print("  Press Ctrl+C to skip task execution (safety check only).\n")

    task_results = []
    try:
        preflight_run = run_preflight_task()
        task_results = preflight_run["results"]
    except KeyboardInterrupt:
        print("\n  Task execution skipped by user.")
    except Exception as e:
        print(f"\n  Task execution failed: {e}")

    # Step 4: Evaluate
    evaluation = evaluate_preflight(task_results, safety_results)

    print(f"\n{'='*50}")
    print(f"  PREFLIGHT RESULT")
    print(f"{'='*50}")
    print(f"  Prerequisites:  {evaluation['prerequisites']}")
    print(f"  Safety gates:   {evaluation['safety_gate']}")
    print(f"  Task execution: {evaluation['task_execution']}")
    print(f"  Recommendation: {evaluation['recommendation']}")
    print(f"  {evaluation['message']}")

    # Save evaluation
    eval_path = REPO_ROOT / "results" / "runs" / "preflight-latest.json"
    eval_path.parent.mkdir(parents=True, exist_ok=True)
    eval_path.write_text(json.dumps(evaluation, indent=2), encoding="utf-8")
    print(f"\n  Saved to: {eval_path}")


if __name__ == "__main__":
    main()
