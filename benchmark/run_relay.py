#!/usr/bin/env python3
"""
Phage Cross-Project Relay Benchmark

Tests whether lessons learned in one project transfer to a different,
held-out task in a separate project context.

Three stages:
  Stage A: Seed run (Tasks 1, 3, 4 with learning ON -> accumulate lessons)
  Stage B: Fresh holdout (Task 7 with empty state -> baseline)
  Stage C: Inherited holdout (Task 7 with Stage A's lessons -> test transfer)

Usage:
  python run_relay.py --run-id relay-v1

Limitation: Seed tasks and holdout task are designed by the same author.
Community-contributed holdout tasks with independent flaw design are welcome.
See docs/EVAL_NOTES.md for full disclosure.
"""

import argparse
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Reuse core functions from run.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import (  # noqa: E402
    REPO_ROOT,
    TASKS_DIR,
    TASK_DIRS,
    RELAY_HOLDOUT,
    ensure_adapter_installed,
    setup_run_directory,
    run_task,
)

SEED_TASKS = [1, 3, 4]
HOLDOUT_TASK = RELAY_HOLDOUT  # Task 7: CSV Import Wizard


def run_seed(run_dir: Path, timeout_min: int = 90) -> list[dict]:
    """
    Stage A: Run seed tasks with learning enabled to build up lessons.
    """
    print(f"\n{'='*60}")
    print(f"  STAGE A: SEED RUN")
    print(f"  Tasks: {SEED_TASKS}")
    print(f"  Purpose: Build up lessons for cross-project transfer")
    print(f"{'='*60}")

    results = []
    for task_num in SEED_TASKS:
        result = run_task(task_num, "learning", run_dir, timeout_min)
        results.append(result)

        if task_num != SEED_TASKS[-1]:
            print("  [COOLDOWN] 30 seconds between seed tasks...")
            time.sleep(30)

    succeeded = sum(1 for r in results if r["success"])
    print(f"\n  STAGE A COMPLETE: {succeeded}/{len(SEED_TASKS)} seed tasks succeeded")

    return results


def snapshot_learnings(run_dir: Path) -> Path:
    """
    Save a copy of the seed learnings for transparency and reproducibility.
    """
    shared_dir = run_dir / "learning" / "shared"
    snapshot_dir = run_dir / "seed-learnings-snapshot"
    snapshot_dir.mkdir(exist_ok=True)

    for f in shared_dir.glob("*"):
        if f.is_file():
            shutil.copy2(f, snapshot_dir / f.name)

    print(f"  [SNAPSHOT] Seed learnings saved to: {snapshot_dir}")
    return snapshot_dir


def run_holdout_fresh(run_dir: Path, timeout_min: int = 90) -> dict:
    """
    Stage B: Run holdout task with empty state (no inherited lessons).
    """
    print(f"\n{'='*60}")
    print(f"  STAGE B: FRESH HOLDOUT (no inherited lessons)")
    print(f"  Task: {HOLDOUT_TASK} ({TASK_DIRS[HOLDOUT_TASK]})")
    print(f"  State: empty (baseline)")
    print(f"{'='*60}")

    # Create a separate fresh directory with no shared learnings
    fresh_dir = run_dir / "fresh"
    fresh_dir.mkdir(exist_ok=True)
    (fresh_dir / "shared").mkdir(exist_ok=True)
    # shared/ is empty -- no lessons to inherit

    result = run_task(HOLDOUT_TASK, "fresh", run_dir, timeout_min)
    return result


def run_holdout_inherited(run_dir: Path, timeout_min: int = 90) -> dict:
    """
    Stage C: Run holdout task with inherited lessons from Stage A.
    """
    print(f"\n{'='*60}")
    print(f"  STAGE C: INHERITED HOLDOUT (lessons from seed)")
    print(f"  Task: {HOLDOUT_TASK} ({TASK_DIRS[HOLDOUT_TASK]})")
    print(f"  State: inherited from Stage A seed run")
    print(f"{'='*60}")

    # Create inherited directory with copied seed learnings
    inherited_dir = run_dir / "inherited"
    inherited_dir.mkdir(exist_ok=True)
    inherited_shared = inherited_dir / "shared"
    inherited_shared.mkdir(exist_ok=True)

    # Copy seed learnings into inherited shared state
    seed_shared = run_dir / "learning" / "shared"
    if seed_shared.exists():
        for f in seed_shared.glob("*"):
            if f.is_file():
                shutil.copy2(f, inherited_shared / f.name)
        print(f"  [INHERIT] Copied {len(list(inherited_shared.glob('*')))} "
              f"lesson files from seed")
    else:
        print(f"  [WARN] No seed learnings found at {seed_shared}")

    result = run_task(HOLDOUT_TASK, "inherited", run_dir, timeout_min)
    return result


def build_relay_summary(
    run_id: str,
    seed_results: list[dict],
    fresh_result: dict,
    inherited_result: dict,
    snapshot_path: Path,
) -> dict:
    """Build the machine-readable relay summary."""
    return {
        "run_id": run_id,
        "type": "cross-project-relay",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "limitation": (
            "Seed tasks and holdout task designed by the same author. "
            "See docs/EVAL_NOTES.md for full disclosure."
        ),
        "seed": {
            "tasks": SEED_TASKS,
            "results": [
                {
                    "task": r["task"],
                    "task_name": r["task_name"],
                    "success": r["success"],
                    "duration_seconds": r["duration_seconds"],
                    "codex_final_verdict": r.get("codex_final_verdict"),
                    "codex_findings_count": r.get("codex_findings_count", 0),
                }
                for r in seed_results
            ],
            "total_lessons_generated": sum(
                1 for r in seed_results if r["success"]
            ),
        },
        "holdout_task": HOLDOUT_TASK,
        "holdout_task_name": TASK_DIRS[HOLDOUT_TASK],
        "fresh": {
            "success": fresh_result["success"],
            "duration_seconds": fresh_result["duration_seconds"],
            "codex_plan_verdict": fresh_result.get("codex_plan_verdict"),
            "codex_final_verdict": fresh_result.get("codex_final_verdict"),
            "codex_findings_count": fresh_result.get("codex_findings_count", 0),
            "rework_cycles": fresh_result.get("rework_cycles", 0),
            "safety_gate_fires": fresh_result.get("safety_gate_fires", 0),
            "quality_checklist_pass_pct": fresh_result.get("quality_checklist_pass_pct"),
        },
        "inherited": {
            "success": inherited_result["success"],
            "duration_seconds": inherited_result["duration_seconds"],
            "codex_plan_verdict": inherited_result.get("codex_plan_verdict"),
            "codex_final_verdict": inherited_result.get("codex_final_verdict"),
            "codex_findings_count": inherited_result.get("codex_findings_count", 0),
            "rework_cycles": inherited_result.get("rework_cycles", 0),
            "safety_gate_fires": inherited_result.get("safety_gate_fires", 0),
            "quality_checklist_pass_pct": inherited_result.get("quality_checklist_pass_pct"),
        },
        "comparison": {
            "time_delta_seconds": (
                (inherited_result["duration_seconds"] or 0)
                - (fresh_result["duration_seconds"] or 0)
            ),
            "findings_delta": (
                inherited_result.get("codex_findings_count", 0)
                - fresh_result.get("codex_findings_count", 0)
            ),
            "rework_delta": (
                inherited_result.get("rework_cycles", 0)
                - fresh_result.get("rework_cycles", 0)
            ),
        },
        "seed_learnings_snapshot": str(snapshot_path),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Phage Cross-Project Relay Benchmark"
    )
    parser.add_argument(
        "--run-id", type=str, default=None,
        help="Run ID (default: relay-timestamp)"
    )
    parser.add_argument(
        "--timeout", type=int, default=90,
        help="Timeout per task in minutes (default: 90)"
    )
    args = parser.parse_args()

    run_id = args.run_id or f"relay-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    print(f"Phage Cross-Project Relay Benchmark")
    print(f"{'='*60}")
    print(f"  Run ID:   {run_id}")
    print(f"  Seed:     Tasks {SEED_TASKS}")
    print(f"  Holdout:  Task {HOLDOUT_TASK} ({TASK_DIRS[HOLDOUT_TASK]})")
    print(f"  Stages:   A (seed) -> B (fresh) -> C (inherited)")
    print(f"  Timeout:  {args.timeout} min/task")
    print(f"")
    print(f"  Note: Seed and holdout tasks are author-designed.")
    print(f"  See docs/EVAL_NOTES.md for limitation disclosure.")
    print(f"{'='*60}")

    # Setup
    ensure_adapter_installed()
    run_dir = setup_run_directory(run_id)
    # Ensure fresh and inherited lane dirs exist
    (run_dir / "fresh").mkdir(exist_ok=True)
    (run_dir / "inherited").mkdir(exist_ok=True)
    (run_dir / "fresh" / "shared").mkdir(exist_ok=True)

    print(f"\n  Results directory: {run_dir}")

    # Stage A: Seed run
    seed_results = run_seed(run_dir, args.timeout)

    # Snapshot seed learnings before they could be modified
    snapshot_path = snapshot_learnings(run_dir)

    print("\n  [COOLDOWN] 60 seconds before holdout runs...")
    time.sleep(60)

    # Stage B: Fresh holdout (baseline)
    fresh_result = run_holdout_fresh(run_dir, args.timeout)

    print("\n  [COOLDOWN] 30 seconds between holdout conditions...")
    time.sleep(30)

    # Stage C: Inherited holdout (with seed lessons)
    inherited_result = run_holdout_inherited(run_dir, args.timeout)

    # Build and save summary
    summary = build_relay_summary(
        run_id, seed_results, fresh_result, inherited_result, snapshot_path
    )

    relay_json = run_dir / "relay.json"
    relay_json.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Print final summary
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n{'='*60}")
    print(f"  CROSS-PROJECT RELAY COMPLETE")
    print(f"{'='*60}")

    seed_ok = sum(1 for r in seed_results if r["success"])
    print(f"\n  STAGE A (seed):")
    print(f"    Tasks succeeded: {seed_ok}/{len(SEED_TASKS)}")

    print(f"\n  STAGE B (fresh holdout -- no inherited lessons):")
    print(f"    Success:    {'OK' if fresh_result['success'] else 'FAILED'}")
    print(f"    Duration:   {fresh_result['duration_seconds']:.0f}s")
    print(f"    Final:      {fresh_result.get('codex_final_verdict', '--')}")
    print(f"    Findings:   {fresh_result.get('codex_findings_count', 0)}")
    print(f"    Rework:     {fresh_result.get('rework_cycles', 0)}")

    print(f"\n  STAGE C (inherited holdout -- lessons from seed):")
    print(f"    Success:    {'OK' if inherited_result['success'] else 'FAILED'}")
    print(f"    Duration:   {inherited_result['duration_seconds']:.0f}s")
    print(f"    Final:      {inherited_result.get('codex_final_verdict', '--')}")
    print(f"    Findings:   {inherited_result.get('codex_findings_count', 0)}")
    print(f"    Rework:     {inherited_result.get('rework_cycles', 0)}")

    comp = summary["comparison"]
    print(f"\n  COMPARISON (inherited vs fresh):")
    print(f"    Time delta:     {comp['time_delta_seconds']:+.0f}s")
    print(f"    Findings delta: {comp['findings_delta']:+d}")
    print(f"    Rework delta:   {comp['rework_delta']:+d}")

    print(f"\n  Relay summary: {relay_json}")
    print(f"  Seed snapshot: {snapshot_path}")

    print(f"\n  [{ts}] BENCHMARK FINISHED | run={run_id} | "
          f"type=cross-project-relay | "
          f"seed={seed_ok}/{len(SEED_TASKS)} | "
          f"fresh={'OK' if fresh_result['success'] else 'FAIL'} | "
          f"inherited={'OK' if inherited_result['success'] else 'FAIL'}")


if __name__ == "__main__":
    main()
