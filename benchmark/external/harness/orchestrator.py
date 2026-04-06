#!/usr/bin/env python3
"""
3-parallel benchmark orchestrator.

Runs 4 arms across selected SWE-bench Verified tasks using 3 worker groups:
  Worker 1 (this process): Arm D (Phage)
  Worker 2 (spawned): Arm A (CC Solo) → Arm C (Self-Audit)
  Worker 3 (spawned): Arm B (Codex Solo)

Usage:
    python orchestrator.py --stage 0    # pilot (5 tasks)
    python orchestrator.py --stage 1    # preview (15 tasks)
    python orchestrator.py --stage 2    # main (50 tasks)
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

SCRIPT_DIR = Path(__file__).parent.parent
ADAPTER = SCRIPT_DIR / "adapters" / "run_arm.py"
RESULTS_BASE = SCRIPT_DIR / "results"


def load_manifest(stage: int) -> list[str]:
    manifest_path = SCRIPT_DIR / f"task_manifest_stage{stage}.json"
    with open(manifest_path) as f:
        data = json.load(f)
    return data["tasks"]


def run_single_task(arm: str, instance_id: str, stage: int,
                    time_cap: int) -> dict:
    """Run a single arm on a single task. Returns metrics dict."""
    workdir = RESULTS_BASE / f"stage-{stage}" / "workspace" / f"arm-{arm}"
    outdir = RESULTS_BASE / f"stage-{stage}" / f"arm-{arm}"

    cmd = [
        sys.executable, str(ADAPTER),
        "--arm", arm,
        "--instance", instance_id,
        "--workdir", str(workdir),
        "--outdir", str(outdir),
        "--time-cap", str(time_cap),
    ]

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True,
            timeout=(time_cap + 10) * 60,  # 10 min buffer for Arm D 3-step pipeline
        )
        success = result.returncode == 0
    except subprocess.TimeoutExpired:
        success = False

    metrics_path = outdir / instance_id / "metrics.json"
    if metrics_path.exists():
        with open(metrics_path) as f:
            return json.load(f)
    return {
        "instance_id": instance_id, "arm": arm,
        "agent_declared_success": False, "local_test_pass": False,
        "timeout": True, "wall_clock_sec": time_cap * 60,
    }


def run_worker_sequential(arms: list[str], tasks: list[str],
                          stage: int, time_cap: int) -> list[dict]:
    """Run arms sequentially on all tasks (for a single worker)."""
    results = []
    for instance_id in tasks:
        for arm in arms:
            print(f"[Worker] Starting arm-{arm.upper()} on {instance_id}",
                  file=sys.stderr)
            metrics = run_single_task(arm, instance_id, stage, time_cap)
            results.append(metrics)
            status = "PASS" if metrics.get("local_test_pass") else "FAIL"
            elapsed = metrics.get("wall_clock_sec", 0)
            print(f"[Worker] arm-{arm.upper()} {instance_id}: {status} "
                  f"({elapsed:.0f}s)", file=sys.stderr)
    return results


def aggregate_results(stage: int):
    """Collect all metrics.json files into a single results.csv and metrics.json."""
    stage_dir = RESULTS_BASE / f"stage-{stage}"
    all_metrics = []

    for arm_dir in sorted(stage_dir.glob("arm-*")):
        arm = arm_dir.name.split("-")[1]
        for metrics_file in sorted(arm_dir.glob("*/metrics.json")):
            with open(metrics_file) as f:
                m = json.load(f)
                m["arm"] = arm
                all_metrics.append(m)

    summary_path = stage_dir / "metrics.json"
    with open(summary_path, "w") as f:
        json.dump(all_metrics, f, indent=2)

    # Generate comparison summary
    arms = ["a", "b", "c", "d"]
    summary = {}
    for arm in arms:
        arm_metrics = [m for m in all_metrics if m["arm"] == arm]
        total = len(arm_metrics)
        if total == 0:
            continue
        passed = sum(1 for m in arm_metrics if m.get("local_test_pass"))
        false_comp = sum(1 for m in arm_metrics
                         if m.get("agent_declared_success") and
                         not m.get("local_test_pass"))
        times = [m["wall_clock_sec"] for m in arm_metrics
                 if m.get("local_test_pass")]
        median_time = sorted(times)[len(times)//2] if times else 0

        summary[arm] = {
            "total": total,
            "passed": passed,
            "solve_rate": round(passed / total * 100, 1),
            "false_completion_count": false_comp,
            "false_completion_rate": round(false_comp / total * 100, 1),
            "median_solve_time_sec": round(median_time, 1),
        }

    comparison_path = stage_dir / "comparison.json"
    with open(comparison_path, "w") as f:
        json.dump(summary, f, indent=2)

    print("\n=== COMPARISON ===", file=sys.stderr)
    print(f"{'Arm':<15} {'Solve Rate':>12} {'False Comp':>12} "
          f"{'Med Time':>10}", file=sys.stderr)
    print("-" * 52, file=sys.stderr)
    for arm in arms:
        if arm in summary:
            s = summary[arm]
            print(f"{'ABCD'[ord(arm)-ord('a')]}: {arm.upper():<10} "
                  f"{s['solve_rate']:>10.1f}% "
                  f"{s['false_completion_rate']:>10.1f}% "
                  f"{s['median_solve_time_sec']:>8.1f}s",
                  file=sys.stderr)

    return summary


def main():
    parser = argparse.ArgumentParser(description="3-parallel benchmark orchestrator")
    parser.add_argument("--stage", type=int, required=True, choices=[0, 1, 2, 3])
    parser.add_argument("--time-cap", type=int, default=30,
                        help="Time cap per task in minutes")
    parser.add_argument("--sequential", action="store_true",
                        help="Run all arms sequentially (no parallelism)")
    parser.add_argument("--arms", type=str, default="abcd",
                        help="Which arms to run (e.g., 'ab' for A+B only)")
    args = parser.parse_args()

    tasks = load_manifest(args.stage)
    print(f"Stage {args.stage}: {len(tasks)} tasks, arms={args.arms}, "
          f"time_cap={args.time_cap}min", file=sys.stderr)

    # Record protocol
    protocol = {
        "stage": args.stage,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task_count": len(tasks),
        "arms": list(args.arms),
        "time_cap_min": args.time_cap,
        "parallel": not args.sequential,
    }
    protocol_dir = RESULTS_BASE / f"stage-{args.stage}"
    protocol_dir.mkdir(parents=True, exist_ok=True)
    with open(protocol_dir / "protocol.json", "w") as f:
        json.dump(protocol, f, indent=2)

    if args.sequential:
        run_worker_sequential(list(args.arms), tasks, args.stage, args.time_cap)
    else:
        # 3-parallel: Worker 1 (D), Worker 2 (A→C), Worker 3 (B)
        workers = []
        if "d" in args.arms:
            workers.append(("d_only", ["d"]))
        ac_arms = [a for a in ["a", "c"] if a in args.arms]
        if ac_arms:
            workers.append(("ac_group", ac_arms))
        if "b" in args.arms:
            workers.append(("b_only", ["b"]))

        with ProcessPoolExecutor(max_workers=len(workers)) as executor:
            futures = {}
            for name, arms in workers:
                f = executor.submit(
                    run_worker_sequential, arms, tasks,
                    args.stage, args.time_cap,
                )
                futures[f] = name

            for future in as_completed(futures):
                name = futures[future]
                try:
                    results = future.result()
                    print(f"[Orchestrator] {name} completed: "
                          f"{len(results)} results", file=sys.stderr)
                except Exception as e:
                    print(f"[Orchestrator] {name} FAILED: {e}",
                          file=sys.stderr)

    summary = aggregate_results(args.stage)
    print("\nBenchmark complete. Results in: "
          f"{RESULTS_BASE / f'stage-{args.stage}'}", file=sys.stderr)


if __name__ == "__main__":
    main()
