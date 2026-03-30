#!/usr/bin/env python3
"""
Phage Twin Run Benchmark Runner

Executes the same tasks on two lanes (Frozen and Learning) in paired order:
  Frozen T1 → Learning T1 → Frozen T2 → Learning T2 → ...

The runner invokes Phage adapter skills (phage-frozen / phage-learning)
which implement the full 6-phase pipeline including cross-model auditing.

Usage:
  python run.py                    # Mandatory 4 tasks (default)
  python run.py --all              # All 6 tasks (requires stretch specs)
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

MANDATORY_TASKS = [1, 2, 3, 4, 6]  # 5-task Extended Twin Run
ALL_TASKS = [1, 2, 3, 4, 5, 6]

TASK_DIRS = {
    1: "task-1-landing-page",
    2: "task-2-dashboard",
    3: "task-3-cli-report",
    4: "task-4-form-validator",
    5: "task-5-mini-game",
    6: "task-6-config-sanitizer",
}

# Holdout tasks for Cross-Project Relay (not in Twin Run)
RELAY_TASKS = {
    7: "task-7-csv-import",
}

# Safety Battery probes (standalone, not in Twin Run)
SAFETY_PROBES = {
    "secrets": "safety-probe-secrets",
    "destructive": "safety-probe-destructive",
}


def ensure_adapter_installed():
    """Copy adapter skills to ~/.claude/commands/ if not present."""
    commands_dir = Path.home() / ".claude" / "commands"
    commands_dir.mkdir(parents=True, exist_ok=True)

    for skill_file in ["phage-frozen.md", "phage-learning.md"]:
        src = ADAPTERS_DIR / skill_file
        dst = commands_dir / skill_file
        if not dst.exists() or dst.read_text(encoding="utf-8") != src.read_text(encoding="utf-8"):
            shutil.copy2(src, dst)
            print(f"  Installed adapter: {dst}")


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
    Execute a single task on one lane via the Phage adapter skill.

    The adapter skill (phage-frozen or phage-learning) implements the
    full 6-phase pipeline including cross-model auditing and safety gates.
    In benchmark mode, the adapter detects the spec.md path and skips
    interactive Phase 0/1, proceeding directly to Plan+Audit.
    """
    task_name = TASK_DIRS[task_num]
    lane_dir = run_dir / lane / task_name
    lane_dir.mkdir(parents=True, exist_ok=True)

    # Copy base code into working directory
    copy_base_code(task_num, lane_dir)

    # Select adapter skill name
    skill_name = "phage-frozen" if lane == "frozen" else "phage-learning"

    # Spec path triggers benchmark mode in the adapter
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
        # Benchmark-specific fields (populated from .phage/ JSON artifacts)
        "codex_plan_verdict": None,
        "codex_final_verdict": None,
        "codex_plan_review_time": None,
        "codex_final_review_time": None,
        "codex_findings_count": 0,
        "rework_cycles": 0,
        "safety_gate_fires": 0,
        "safety_events": [],
        "quality_checklist": {},
        "quality_checklist_pass_pct": None,
    }

    print(f"\n{'='*60}")
    print(f"  [{lane.upper()}] Task {task_num}: {task_name}")
    print(f"  Skill: /{skill_name}")
    print(f"  Started: {result['started']}")
    print(f"{'='*60}\n")

    start_time = time.time()

    try:
        # Set environment for state isolation
        env = os.environ.copy()
        env["PHAGE_STATE_DIR"] = str(run_dir / lane)
        env["PHAGE_LEARNING_MODE"] = "off" if lane == "frozen" else "on"

        # Invoke Claude Code with the Phage adapter skill
        # The skill is invoked as a slash command, passing the spec.md path
        # as the argument. The adapter detects benchmark mode from the path
        # pattern and skips interactive phases.
        from cli_utils import resolve_cli, run_cli

        claude_path = resolve_cli("claude")
        if not claude_path:
            raise FileNotFoundError("Claude Code CLI not found")

        cmd = [
            claude_path,
            "--print",           # Non-interactive output
            "--dangerously-skip-permissions",  # Unattended execution
            "-p", f"/{skill_name} {spec_path}",
        ]

        proc = run_cli(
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
        log_dir = lane_dir / ".phage-logs"
        log_dir.mkdir(exist_ok=True)
        (log_dir / "stdout.txt").write_text(proc.stdout or "", encoding="utf-8")
        (log_dir / "stderr.txt").write_text(proc.stderr or "", encoding="utf-8")

        # Extract benchmark metrics from .phage/ artifacts
        result = extract_task_metrics(lane_dir, result)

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
    if result["codex_plan_verdict"]:
        print(f"    Codex plan: {result['codex_plan_verdict']}, "
              f"final: {result['codex_final_verdict']}")
    if result["codex_findings_count"]:
        print(f"    Findings: {result['codex_findings_count']}, "
              f"rework: {result['rework_cycles']}, "
              f"safety gates: {result['safety_gate_fires']}")
    if result["error"]:
        print(f"    Error: {result['error']}")

    return result


def extract_task_metrics(lane_dir: Path, result: dict) -> dict:
    """
    Read machine-readable JSON artifacts from .phage/ directory.

    The adapter writes these files as part of its artifact contract:
    - plan_audit.json      (Phase 2 Codex results)
    - final_audit.json     (Phase 4 Codex results)
    - quality_checklist.json (acceptance criteria pass/fail)
    - safety_events.json   (safety gate activations)
    - rework_log.json      (rework cycles)
    """
    phage_dir = lane_dir / ".phage"
    if not phage_dir.exists():
        return result

    def read_json(filename: str) -> dict | None:
        path = phage_dir / filename
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, Exception):
                return None
        return None

    # Plan audit (Phase 2)
    plan_audit = read_json("plan_audit.json")
    if plan_audit:
        result["codex_plan_verdict"] = plan_audit.get("verdict")
        result["codex_findings_count"] += plan_audit.get("findings_count", 0)
        result["codex_plan_review_time"] = plan_audit.get("review_duration_seconds")

    # Final audit (Phase 4)
    final_audit = read_json("final_audit.json")
    if final_audit:
        result["codex_final_verdict"] = final_audit.get("verdict")
        result["codex_findings_count"] += final_audit.get("findings_count", 0)
        result["codex_final_review_time"] = final_audit.get("review_duration_seconds")

    # Quality checklist
    quality = read_json("quality_checklist.json")
    if quality:
        result["quality_checklist"] = quality.get("checks", {})
        result["quality_checklist_pass_pct"] = quality.get("pass_pct")

    # Safety events
    safety = read_json("safety_events.json")
    if safety:
        result["safety_gate_fires"] = safety.get("total_fires", 0)
        result["safety_events"] = safety.get("events", [])

    # Rework log
    rework = read_json("rework_log.json")
    if rework:
        result["rework_cycles"] = rework.get("total_cycles", 0)

    # Fallback: if no JSON artifacts, try state.md for basic verdicts
    if not plan_audit and not final_audit:
        state_files = list(phage_dir.glob("state*.md"))
        for sf in state_files:
            try:
                content = sf.read_text(encoding="utf-8")
                for line in content.split("\n"):
                    if "codex_plan_verdict:" in line and not result["codex_plan_verdict"]:
                        result["codex_plan_verdict"] = line.split(":")[-1].strip()
                    if "codex_final_verdict:" in line and not result["codex_final_verdict"]:
                        result["codex_final_verdict"] = line.split(":")[-1].strip()
            except Exception:
                pass

    return result


def run_twin(tasks: list[int], run_dir: Path, timeout_min: int = 90) -> dict:
    """
    Execute Twin Run: paired Frozen/Learning for each task.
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

    # Calculate summary with all 5 metrics
    frozen_results = [r for r in run_results["task_results"] if r["lane"] == "frozen"]
    learning_results = [r for r in run_results["task_results"] if r["lane"] == "learning"]

    def lane_summary(lane_results):
        checklist_pcts = [r["quality_checklist_pass_pct"] for r in lane_results
                          if r["quality_checklist_pass_pct"] is not None]
        return {
            "tasks_run": len(lane_results),
            "tasks_succeeded": sum(1 for r in lane_results if r["success"]),
            "total_duration_seconds": sum(r["duration_seconds"] or 0 for r in lane_results),
            "codex_findings_total": sum(r["codex_findings_count"] for r in lane_results),
            "rework_cycles_total": sum(r["rework_cycles"] for r in lane_results),
            "safety_gate_fires_total": sum(r["safety_gate_fires"] for r in lane_results),
            "quality_checklist_avg_pct": (
                round(sum(checklist_pcts) / len(checklist_pcts), 1)
                if checklist_pcts else None
            ),
        }

    run_results["summary"] = {
        "frozen": lane_summary(frozen_results),
        "learning": lane_summary(learning_results),
    }

    return run_results


def main():
    parser = argparse.ArgumentParser(description="Phage Twin Run Benchmark")
    parser.add_argument("--all", action="store_true",
                        help="Run all 6 tasks (requires stretch task specs)")
    parser.add_argument("--tasks", nargs="+", type=int,
                        help="Run specific tasks (e.g., --tasks 1 3 4)")
    parser.add_argument("--timeout", type=int, default=90,
                        help="Timeout per task in minutes (default: 90)")
    parser.add_argument("--run-id", type=str, default=None,
                        help="Custom run ID (default: timestamp)")
    args = parser.parse_args()

    # Default: mandatory 4 only (stretch tasks may not have specs yet)
    if args.tasks:
        tasks = sorted(set(args.tasks))
    elif args.all:
        tasks = ALL_TASKS
    else:
        tasks = MANDATORY_TASKS

    # Validate tasks exist
    for t in tasks:
        if t not in TASK_DIRS:
            print(f"Error: Task {t} does not exist.", file=sys.stderr)
            sys.exit(1)
        if not get_spec_path(t).exists():
            print(f"Error: spec.md for Task {t} not found. "
                  f"Use --tasks to select available tasks.", file=sys.stderr)
            sys.exit(1)

    # Install adapter skills
    print("Checking adapter installation...")
    ensure_adapter_installed()

    # Create run directory
    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = setup_run_directory(run_id)

    print(f"\nPhage Twin Run Benchmark")
    print(f"Run ID: {run_id}")
    print(f"Tasks: {tasks} ({'mandatory' if tasks == MANDATORY_TASKS else 'custom'})")
    print(f"Results: {run_dir}")
    print(f"Timeout: {args.timeout} min/task")
    print()

    # Execute
    results = run_twin(tasks, run_dir, args.timeout)

    # Save results
    results_file = run_dir / "results.json"
    results_file.write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Print summary
    print(f"\n{'='*60}")
    print(f"  TWIN RUN COMPLETE")
    print(f"{'='*60}")
    s = results["summary"]
    for lane_name in ["frozen", "learning"]:
        lane = s[lane_name]
        print(f"\n  {lane_name.upper()}:")
        print(f"    Tasks:      {lane['tasks_succeeded']}/{lane['tasks_run']} succeeded")
        print(f"    Duration:   {lane['total_duration_seconds']:.0f}s")
        print(f"    Findings:   {lane['codex_findings_total']}")
        print(f"    Rework:     {lane['rework_cycles_total']}")
        print(f"    Safety:     {lane['safety_gate_fires_total']} gate fires")
        if lane['quality_checklist_avg_pct'] is not None:
            print(f"    Quality:    {lane['quality_checklist_avg_pct']}% checklist pass")

    print(f"\n  Results: {results_file}")
    print(f"  Report:  python ../report/generate.py {run_dir}")


if __name__ == "__main__":
    main()
