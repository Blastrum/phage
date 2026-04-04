#!/usr/bin/env python3
"""
Evaluate benchmark patches using SWE-bench official Docker harness.

Collects patch.diff files from stage results, builds a predictions JSONL,
and runs swebench.harness.run_evaluation via WSL2 Docker.

Usage:
    python evaluate_patches.py --stage 1
    python evaluate_patches.py --stage 0 --arms bd
    python evaluate_patches.py --stage 1 --instance django__django-16263 --arm a
    python evaluate_patches.py --stage 0 1   # both stages
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.parent
RESULTS_BASE = SCRIPT_DIR / "results"
DATASET_NAME = "princeton-nlp/SWE-bench_Verified"
SPLIT = "test"
TIMEOUT = 1800  # 30 min per instance


def win_to_wsl_path(win_path: str) -> str:
    """Convert Windows path to WSL path."""
    p = str(win_path).replace("\\", "/")
    if len(p) >= 3 and p[1:3] == ":/":
        drive = p[0].lower()
        p = f"/mnt/{drive}/{p[3:]}"
    return p


def collect_patches(stages: list[int], arms: str, instance: str | None) -> list[dict]:
    """Collect all patches into prediction dicts grouped by (arm, stage)."""
    predictions = []

    for stage in stages:
        manifest_path = SCRIPT_DIR / f"task_manifest_stage{stage}.json"
        if not manifest_path.exists():
            print(f"  [WARN] No manifest for stage {stage}, skipping", file=sys.stderr)
            continue

        with open(manifest_path) as f:
            tasks = json.load(f)["tasks"]

        if instance:
            tasks = [t for t in tasks if t == instance]

        for arm in arms:
            for task_id in tasks:
                patch_path = (
                    RESULTS_BASE / f"stage-{stage}" / f"arm-{arm}" / task_id / "patch.diff"
                )
                if not patch_path.exists():
                    print(f"  [SKIP] No patch: arm-{arm}/{task_id} (stage {stage})",
                          file=sys.stderr)
                    continue

                patch_content = patch_path.read_text(encoding="utf-8", errors="replace")
                if not patch_content.strip():
                    print(f"  [SKIP] Empty patch: arm-{arm}/{task_id}", file=sys.stderr)
                    continue

                predictions.append({
                    "instance_id": task_id,
                    "model_name_or_path": f"phage-bench-arm-{arm}",
                    "model_patch": patch_content,
                    "_arm": arm,
                    "_stage": stage,
                })

    return predictions


def write_predictions_jsonl(predictions: list[dict], output_path: Path) -> Path:
    """Write predictions in JSONL format (SWE-bench compatible)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for pred in predictions:
            row = {
                "instance_id": pred["instance_id"],
                "model_name_or_path": pred["model_name_or_path"],
                "model_patch": pred["model_patch"],
            }
            f.write(json.dumps(row) + "\n")
    return output_path


def run_evaluation_wsl(
    predictions_path: Path,
    instance_ids: list[str],
    run_id: str,
    report_dir: Path,
    max_workers: int = 2,
) -> int:
    """Run SWE-bench Docker evaluation via WSL2.

    SWE-bench writes its report JSON to CWD, so we cd into report_dir first.
    """
    wsl_pred = win_to_wsl_path(str(predictions_path.resolve()))
    wsl_report = win_to_wsl_path(str(report_dir.resolve()))

    instance_args = " ".join(instance_ids)

    cmd = (
        f"source ~/swebench-env/bin/activate && "
        f"cd \"{wsl_report}\" && "
        f"python -m swebench.harness.run_evaluation "
        f"--dataset_name {DATASET_NAME} "
        f"--split {SPLIT} "
        f"--predictions_path \"{wsl_pred}\" "
        f"--instance_ids {instance_args} "
        f"--run_id {run_id} "
        f"--max_workers {max_workers} "
        f"--timeout {TIMEOUT} "
        f"--cache_level env "
        f"2>&1"
    )

    print(f"\n  [harness] Running SWE-bench Docker evaluation...", file=sys.stderr)
    print(f"  [harness] run_id={run_id}, {len(instance_ids)} instances", file=sys.stderr)
    print(f"  [harness] CWD: {wsl_report}", file=sys.stderr)

    try:
        result = subprocess.run(
            ["wsl", "-d", "Ubuntu", "--", "bash", "-c", cmd],
            capture_output=False,  # stream to stderr for live progress
            timeout=TIMEOUT * len(instance_ids) + 600,  # generous timeout
        )
        return result.returncode
    except subprocess.TimeoutExpired:
        print("  [harness] TIMEOUT exceeded for entire batch", file=sys.stderr)
        return -1


def parse_reports(run_id: str, model_name: str, report_dir: Path) -> list[dict]:
    """Parse SWE-bench summary report to extract resolved status.

    SWE-bench v4.1 writes: {model_name}.{run_id}.json to CWD (=report_dir).
    Report contains resolved_ids, unresolved_ids, error_ids lists.
    """
    results = []

    # SWE-bench v4.1 format: {model}.{run_id}.json
    report_name = f"{model_name.replace('/', '__')}.{run_id}.json"
    summary_path = report_dir / report_name

    if not summary_path.exists():
        print(f"  [WARN] Report not found: {summary_path}", file=sys.stderr)
        # Try alternate name patterns
        for f in report_dir.glob(f"*{run_id}*.json"):
            if f.name != f"eval_results_s{run_id[-1]}.json":
                summary_path = f
                print(f"  [INFO] Found alternate report: {f.name}", file=sys.stderr)
                break
        else:
            return results

    with open(summary_path, encoding="utf-8") as f:
        report = json.load(f)

    for iid in report.get("resolved_ids", []):
        results.append({"instance_id": iid, "resolved": True, "status": "resolved"})
    for iid in report.get("unresolved_ids", []):
        results.append({"instance_id": iid, "resolved": False, "status": "unresolved"})
    for iid in report.get("error_ids", []):
        results.append({"instance_id": iid, "resolved": False, "status": "error"})

    print(f"  [report] {report_name}: "
          f"{len(report.get('resolved_ids', []))} resolved, "
          f"{len(report.get('unresolved_ids', []))} unresolved, "
          f"{len(report.get('error_ids', []))} error", file=sys.stderr)

    return results


def parse_report_from_logs(run_id: str, model_name: str) -> dict:
    """Parse individual report files from the SWE-bench log directory."""
    results = {}
    # The logs are in WSL filesystem: ~/logs/run_evaluation/{run_id}/{model}/{instance}/report.json
    # Read via wsl command
    cmd = (
        f"source ~/swebench-env/bin/activate && "
        f"python -c \""
        f"import json, pathlib; "
        f"log_dir = pathlib.Path('logs/run_evaluation/{run_id}/{model_name.replace('/', '__')}'); "
        f"results = {{}}; "
        f"[results.update(json.loads(p.read_text())) for p in log_dir.glob('*/report.json') if p.exists()]; "
        f"print(json.dumps(results))"
        f"\""
    )

    try:
        result = subprocess.run(
            ["wsl", "-d", "Ubuntu", "--", "bash", "-c", cmd],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout.strip())
    except Exception as e:
        print(f"  [WARN] Failed to parse logs: {e}", file=sys.stderr)

    return {}


def evaluate_arm_stage(arm: str, stage: int, preds: list[dict],
                       report_dir: Path, max_workers: int) -> list[dict]:
    """Evaluate predictions for a single arm + stage combination."""
    if not preds:
        return []

    model_name = f"phage-bench-arm-{arm}"
    run_id = f"phage-s{stage}-arm-{arm}"

    # Write predictions JSONL
    pred_path = report_dir / f"predictions_s{stage}_arm_{arm}.jsonl"
    write_predictions_jsonl(preds, pred_path)

    instance_ids = [p["instance_id"] for p in preds]
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"  Arm {arm.upper()} Stage {stage}: {len(instance_ids)} patches", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

    # Run Docker evaluation
    rc = run_evaluation_wsl(pred_path, instance_ids, run_id, report_dir, max_workers)

    # Parse results - try summary report first
    results = parse_reports(run_id, model_name, report_dir)

    if not results:
        # Try individual log files
        log_results = parse_report_from_logs(run_id, model_name)
        for iid, info in log_results.items():
            resolved = info.get("resolved", False) if isinstance(info, dict) else False
            results.append({
                "instance_id": iid,
                "resolved": resolved,
                "status": "resolved" if resolved else "unresolved",
            })

    # Tag results
    for r in results:
        r["arm"] = arm
        r["stage"] = stage

    # Report missing evaluations
    evaluated_ids = {r["instance_id"] for r in results}
    for iid in instance_ids:
        if iid not in evaluated_ids:
            results.append({
                "instance_id": iid, "arm": arm, "stage": stage,
                "resolved": False, "status": "missing_report",
            })

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate patches with SWE-bench Docker harness"
    )
    parser.add_argument("--stage", type=int, nargs="+", required=True,
                        help="Stage(s) to evaluate (e.g. --stage 0 1)")
    parser.add_argument("--arms", type=str, default="abcd",
                        help="Arms to evaluate (e.g. 'abcd' or 'ad')")
    parser.add_argument("--instance", type=str, default=None,
                        help="Evaluate a single instance only")
    parser.add_argument("--max-workers", type=int, default=2,
                        help="Max parallel Docker workers")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be evaluated without running")
    args = parser.parse_args()

    stages = args.stage
    print(f"[evaluate_patches] Stages: {stages}, Arms: {args.arms}", file=sys.stderr)

    # Collect all patches
    all_predictions = collect_patches(stages, args.arms, args.instance)
    print(f"[evaluate_patches] Found {len(all_predictions)} patches total", file=sys.stderr)

    if args.dry_run:
        for arm in args.arms:
            arm_preds = [p for p in all_predictions if p["_arm"] == arm]
            print(f"\n  Arm {arm.upper()}: {len(arm_preds)} patches")
            for p in arm_preds:
                print(f"    stage-{p['_stage']}/{p['instance_id']}")
        return

    # Evaluate per (arm, stage) to avoid instance_id collisions
    report_dir = RESULTS_BASE / "docker_eval"
    report_dir.mkdir(parents=True, exist_ok=True)

    all_results = []
    for stage in stages:
        for arm in args.arms:
            arm_stage_preds = [
                p for p in all_predictions
                if p["_arm"] == arm and p["_stage"] == stage
            ]
            if not arm_stage_preds:
                print(f"\n  Arm {arm.upper()} Stage {stage}: no patches, skipping",
                      file=sys.stderr)
                continue

            results = evaluate_arm_stage(
                arm, stage, arm_stage_preds, report_dir, args.max_workers
            )
            all_results.extend(results)

    # Save combined results
    output_path = report_dir / f"eval_results_s{''.join(str(s) for s in stages)}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[evaluate_patches] Results saved to {output_path}", file=sys.stderr)

    # Summary
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"  EVALUATION SUMMARY", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)
    for arm in args.arms:
        arm_r = [r for r in all_results if r["arm"] == arm]
        if not arm_r:
            continue
        total = len(arm_r)
        resolved = sum(1 for r in arm_r if r["resolved"])
        print(f"  Arm {arm.upper()}: {resolved}/{total} resolved "
              f"({100*resolved/total:.1f}%)", file=sys.stderr)

        # Per-stage breakdown
        for stage in stages:
            stage_r = [r for r in arm_r if r.get("stage") == stage]
            if stage_r:
                s_resolved = sum(1 for r in stage_r if r["resolved"])
                print(f"    Stage {stage}: {s_resolved}/{len(stage_r)}", file=sys.stderr)

    print(f"\n  Results: {output_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
