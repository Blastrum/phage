#!/usr/bin/env python3
"""
TwoPass Twin Run Benchmark Runner

Executes the same tasks on two lanes (Frozen and Learning) in paired order:
  Frozen T1 → Learning T1 → Frozen T2 → Learning T2 → ...

Usage:
  python run.py                    # Full run (all 6 tasks)
  python run.py --mandatory-only   # Mandatory 4 tasks only
  python run.py --tasks 1 3 4      # Specific tasks
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_DIR = Path(__file__).resolve().parent
TASKS_DIR = BENCHMARK_DIR / "tasks"
RESULTS_DIR = REPO_ROOT / "results" / "runs"
ADAPTERS_DIR = REPO_ROOT / "adapters" / "claude-code"

MANDATORY_TASKS = [1, 3, 4, 6]
ALL_TASKS = [1, 2, 3, 4, 5, 6]

TASK_DIRS = {
    1: "task-1-landing-page",
    2: "task-2-dashboard",
    3: "task-3-cli-report",
    4: "task-4-form-validator",
    5: "task-5-mini-game",
    6: "task-6-config-sanitizer",
}


def setup_run_directory(run_id: str) -> Path:
    """Create a fresh run directory with frozen/learning subdirs."""
    run_dir = RESULTS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "frozen").mkdir(exist_ok=True)
    (run_dir / "learning").mkdir(exist_ok=True)
    (run_dir / "learning" / "shared").mkdir(exist_ok=True)
    return run_dir


def copy_base_code(task_num: int, dest_dir: Path):
    """Copy task base code to the working directory."""
    src = TASKS_DIR / TASK_DIRS[task_num] / "base"
    if src.exists():
        shutil.copytree(src, dest_dir, dirs_exist_ok=True)


def get_spec_path(task_num: int) -> Path:
    """Get the spec.md path for a task."""
    return TASKS_DIR / TASK_DIRS[task_num] / "spec.md"


def run_task(task_num: int, lane: str, run_dir: Path, timeout_min: int = 90) -> dict:
    """
    Execute a single task on one lane.

    Returns a result dict with timing, success, and metadata.
    """
    task_name = TASK_DIRS[task_num]
    lane_dir = run_dir / lane / task_name
    lane_dir.mkdir(parents=True, exist_ok=True)

    # Copy base code
    copy_base_code(task_num, lane_dir)

    # Select adapter skill
    if lane == "frozen":
        skill = "twopass-frozen"
    else:
        skill = "twopass-learning"

    spec_path = get_spec_path(task_num)

    result = {
        "task": task_num,
        "task_name": task_name,
        "lane": lane,
        "started": datetime.now(timezone.utc).isoformat(),
        "completed": None,
        "duration_seconds": None,
        "success": False,
        "exit_code": None,
        "error": None,
    }

    print(f"\n{'='*60}")
    print(f"  [{lane.upper()}] Task {task_num}: {task_name}")
    print(f"  Started: {result['started']}")
    print(f"{'='*60}\n")

    start_time = time.time()

    try:
        # Build the Claude Code invocation
        # In benchmark mode, passing spec.md triggers non-interactive execution
        env = os.environ.copy()
        env["TWOPASS_STATE_DIR"] = str(run_dir / lane)
        env["TWOPASS_LEARNING_MODE"] = "off" if lane == "frozen" else "on"

        cmd = [
            "claude",
            "-p", str(spec_path),
            "--allowedTools", "Edit,Write,Read,Bash,Glob,Grep",
            "--max-turns", "50",
        ]

        proc = subprocess.run(
            cmd,
            cwd=str(lane_dir),
            env=env,
            timeout=timeout_min * 60,
            capture_output=True,
            text=True,
        )

        result["exit_code"] = proc.returncode
        result["success"] = proc.returncode == 0

        # Save stdout/stderr for debugging
        log_dir = lane_dir / ".twopass-logs"
        log_dir.mkdir(exist_ok=True)
        (log_dir / "stdout.txt").write_text(proc.stdout or "", encoding="utf-8")
        (log_dir / "stderr.txt").write_text(proc.stderr or "", encoding="utf-8")

    except subprocess.TimeoutExpired:
        result["error"] = f"Timeout after {timeout_min} minutes"
        result["success"] = False
    except FileNotFoundError:
        result["error"] = "Claude Code CLI not found. Is it installed?"
        result["success"] = False
    except Exception as e:
        result["error"] = str(e)
        result["success"] = False

    elapsed = time.time() - start_time
    result["completed"] = datetime.now(timezone.utc).isoformat()
    result["duration_seconds"] = round(elapsed, 1)

    status = "OK" if result["success"] else "FAILED"
    print(f"  [{lane.upper()}] Task {task_num}: {status} ({elapsed:.0f}s)")
    if result["error"]:
        print(f"  Error: {result['error']}")

    return result


def run_twin(tasks: list[int], run_dir: Path, timeout_min: int = 90) -> dict:
    """
    Execute Twin Run: paired Frozen/Learning for each task.

    Returns the full run results.
    """
    run_results = {
        "run_id": run_dir.name,
        "started": datetime.now(timezone.utc).isoformat(),
        "tasks_requested": tasks,
        "task_results": [],
        "summary": {},
    }

    for task_num in tasks:
        # Paired execution: Frozen first, then Learning
        frozen_result = run_task(task_num, "frozen", run_dir, timeout_min)
        run_results["task_results"].append(frozen_result)

        # Cooldown between lanes
        print("  [COOLDOWN] 30 seconds between lanes...")
        time.sleep(30)

        learning_result = run_task(task_num, "learning", run_dir, timeout_min)
        run_results["task_results"].append(learning_result)

        # Cooldown between task pairs
        if task_num != tasks[-1]:
            print("  [COOLDOWN] 60 seconds between task pairs...")
            time.sleep(60)

    run_results["completed"] = datetime.now(timezone.utc).isoformat()

    # Calculate summary
    frozen_results = [r for r in run_results["task_results"] if r["lane"] == "frozen"]
    learning_results = [r for r in run_results["task_results"] if r["lane"] == "learning"]

    run_results["summary"] = {
        "frozen": {
            "tasks_run": len(frozen_results),
            "tasks_succeeded": sum(1 for r in frozen_results if r["success"]),
            "total_duration_seconds": sum(r["duration_seconds"] or 0 for r in frozen_results),
        },
        "learning": {
            "tasks_run": len(learning_results),
            "tasks_succeeded": sum(1 for r in learning_results if r["success"]),
            "total_duration_seconds": sum(r["duration_seconds"] or 0 for r in learning_results),
        },
    }

    return run_results


def main():
    parser = argparse.ArgumentParser(description="TwoPass Twin Run Benchmark")
    parser.add_argument("--mandatory-only", action="store_true",
                        help="Run only mandatory tasks (1, 3, 4, 6)")
    parser.add_argument("--tasks", nargs="+", type=int,
                        help="Run specific tasks (e.g., --tasks 1 3 4)")
    parser.add_argument("--timeout", type=int, default=90,
                        help="Timeout per task in minutes (default: 90)")
    parser.add_argument("--run-id", type=str, default=None,
                        help="Custom run ID (default: timestamp)")
    args = parser.parse_args()

    # Determine which tasks to run
    if args.tasks:
        tasks = sorted(set(args.tasks))
    elif args.mandatory_only:
        tasks = MANDATORY_TASKS
    else:
        tasks = ALL_TASKS

    # Validate tasks exist
    for t in tasks:
        if t not in TASK_DIRS:
            print(f"Error: Task {t} does not exist.", file=sys.stderr)
            sys.exit(1)
        if not get_spec_path(t).exists():
            print(f"Error: spec.md for Task {t} not found.", file=sys.stderr)
            sys.exit(1)

    # Create run directory
    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = setup_run_directory(run_id)

    print(f"TwoPass Twin Run Benchmark")
    print(f"Run ID: {run_id}")
    print(f"Tasks: {tasks}")
    print(f"Results: {run_dir}")
    print(f"Timeout: {args.timeout} min/task")
    print()

    # Execute
    results = run_twin(tasks, run_dir, args.timeout)

    # Save results
    results_file = run_dir / "results.json"
    results_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    # Print summary
    print(f"\n{'='*60}")
    print(f"  TWIN RUN COMPLETE")
    print(f"{'='*60}")
    s = results["summary"]
    print(f"  Frozen:   {s['frozen']['tasks_succeeded']}/{s['frozen']['tasks_run']} succeeded"
          f"  ({s['frozen']['total_duration_seconds']:.0f}s)")
    print(f"  Learning: {s['learning']['tasks_succeeded']}/{s['learning']['tasks_run']} succeeded"
          f"  ({s['learning']['total_duration_seconds']:.0f}s)")
    print(f"\n  Results saved to: {results_file}")
    print(f"  To generate report: python ../report/generate.py {run_dir}")


if __name__ == "__main__":
    main()
