#!/usr/bin/env python3
"""
Evaluate benchmark patches using SWE-bench official harness via WSL2.

Reads patch.diff files from stage results and runs them through the
SWE-bench evaluation pipeline in WSL2 Ubuntu.

Usage:
    python evaluate_patches.py --stage 1
    python evaluate_patches.py --stage 1 --arms bd   # specific arms only
    python evaluate_patches.py --stage 1 --instance django__django-16263 --arm b
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.parent
RESULTS_BASE = SCRIPT_DIR / "results"
WSL_VENV = "source ~/swebench-env/bin/activate"


def win_to_wsl_path(win_path: str) -> str:
    """Convert Windows path to WSL path."""
    p = str(win_path).replace("\\", "/")
    if p[1:3] == ":/":
        drive = p[0].lower()
        p = f"/mnt/{drive}/{p[3:]}"
    return p


def evaluate_single(instance_id: str, arm: str, stage: int) -> dict:
    """Evaluate a single patch using SWE-bench harness in WSL2."""
    patch_path = RESULTS_BASE / f"stage-{stage}" / f"arm-{arm}" / instance_id / "patch.diff"

    if not patch_path.exists():
        return {"instance_id": instance_id, "arm": arm,
                "status": "no_patch", "resolved": False}

    patch_content = patch_path.read_text(encoding="utf-8", errors="replace")
    if not patch_content.strip():
        return {"instance_id": instance_id, "arm": arm,
                "status": "empty_patch", "resolved": False}

    # Create predictions JSON for SWE-bench
    predictions = [{
        "instance_id": instance_id,
        "model_name_or_path": f"phage-bench-arm-{arm}",
        "model_patch": patch_content,
    }]

    # Write predictions to a temp file accessible from WSL
    pred_dir = RESULTS_BASE / f"stage-{stage}" / "eval_tmp"
    pred_dir.mkdir(parents=True, exist_ok=True)
    pred_file = pred_dir / f"pred_{arm}_{instance_id}.json"
    pred_file.write_text(json.dumps(predictions, indent=2), encoding="utf-8")

    wsl_pred = win_to_wsl_path(str(pred_file.resolve()))
    wsl_output = win_to_wsl_path(str((pred_dir / f"result_{arm}_{instance_id}").resolve()))

    # Run SWE-bench evaluation in WSL2
    eval_cmd = (
        f'{WSL_VENV} && '
        f'python -m swebench.harness.run_evaluation '
        f'--predictions_path "{wsl_pred}" '
        f'--swe_bench_tasks "{instance_id}" '
        f'--log_dir "{wsl_output}" '
        f'--testbed /tmp/swebench_testbed '
        f'--timeout 300 '
        f'--verbose 2>&1'
    )

    print(f"  [eval] {arm.upper()}/{instance_id}: running SWE-bench harness...",
          file=sys.stderr)

    try:
        result = subprocess.run(
            ["wsl", "-d", "Ubuntu", "--", "bash", "-c", eval_cmd],
            capture_output=True, text=True, timeout=600,
            encoding="utf-8", errors="replace",
        )
        output = result.stdout + result.stderr
        resolved = "RESOLVED" in output.upper() or '"resolved": true' in output.lower()

        return {
            "instance_id": instance_id,
            "arm": arm,
            "status": "evaluated",
            "resolved": resolved,
            "harness_exit_code": result.returncode,
            "harness_output_tail": output[-500:],
        }
    except subprocess.TimeoutExpired:
        return {"instance_id": instance_id, "arm": arm,
                "status": "harness_timeout", "resolved": False}
    except Exception as e:
        return {"instance_id": instance_id, "arm": arm,
                "status": f"error: {e}", "resolved": False}


def main():
    parser = argparse.ArgumentParser(description="Evaluate patches with SWE-bench harness")
    parser.add_argument("--stage", type=int, required=True)
    parser.add_argument("--arms", type=str, default="abcd")
    parser.add_argument("--instance", type=str, default=None,
                        help="Evaluate a single instance only")
    args = parser.parse_args()

    # Load task list
    manifest_path = SCRIPT_DIR / f"task_manifest_stage{args.stage}.json"
    with open(manifest_path) as f:
        tasks = json.load(f)["tasks"]

    if args.instance:
        tasks = [args.instance]

    results = []
    for arm in args.arms:
        for task in tasks:
            r = evaluate_single(task, arm, args.stage)
            results.append(r)
            status = "RESOLVED" if r["resolved"] else r["status"]
            print(f"  [{arm.upper()}] {task}: {status}", file=sys.stderr)

    # Save results
    eval_path = RESULTS_BASE / f"stage-{args.stage}" / "eval_results.json"
    with open(eval_path, "w") as f:
        json.dump(results, f, indent=2)

    # Summary
    print("\n=== Evaluation Summary ===", file=sys.stderr)
    for arm in args.arms:
        arm_r = [r for r in results if r["arm"] == arm]
        total = len(arm_r)
        resolved = sum(1 for r in arm_r if r["resolved"])
        print(f"  Arm {arm.upper()}: {resolved}/{total} resolved", file=sys.stderr)


if __name__ == "__main__":
    main()
