#!/usr/bin/env python3
"""
Run the BigCodeBench final external anchor using a completed growth run's
learned state, then write baseline/final anchor artifacts back into the
growth run and regenerate aggregate evidence.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from run import ensure_adapter_installed, run_spec_task
from run_bigcodebench_poc import (
    DOCKER_IMAGE,
    TASK_FILE,
    build_ground_truth_code,
    build_spec,
    parse_eval,
    read_candidate_code,
    read_json,
    run_docker_eval,
    write_json,
    write_jsonl,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_DIR = Path(__file__).resolve().parent
RESULTS_ROOT = REPO_ROOT / "results" / "runs"
GENERATED_TASK_DIR = BENCHMARK_DIR / "generated" / "bigcodebench-final-anchor" / "task-19-files-zip"
EVIDENCE_FILE = REPO_ROOT / "results" / "evidence" / "bigcodebench-final-anchor.json"
POC_EVIDENCE_FILE = REPO_ROOT / "results" / "evidence" / "bigcodebench-poc.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_fresh_run_dir(run_dir: Path):
    if run_dir.exists() and any(run_dir.iterdir()):
        raise FileExistsError(
            f"{run_dir} already exists. Use a new --run-id instead of overwriting."
        )
    run_dir.mkdir(parents=True, exist_ok=True)


def materialize_task(task: dict) -> tuple[Path, Path]:
    base_dir = GENERATED_TASK_DIR / "base"
    base_dir.mkdir(parents=True, exist_ok=True)
    solution_path = base_dir / "solution.py"
    spec_path = GENERATED_TASK_DIR / "spec.md"
    solution_path.write_text(task["complete_prompt"], encoding="utf-8")
    spec_path.write_text(build_spec(task), encoding="utf-8")
    return spec_path, base_dir


def write_override_dataset(task: dict, run_dir: Path) -> Path:
    dataset_path = run_dir / "external-anchor" / "task-19-dataset.jsonl"
    dataset_row = {
        "task_id": task["source"]["task_id"],
        "entry_point": task["entry_point"],
        "instruct_prompt": task["instruct_prompt"],
        "complete_prompt": task["complete_prompt"],
        "code_prompt": task["code_prompt"],
        "canonical_solution": task["canonical_solution"],
        "test": task["test"],
        "libs": task.get("libs"),
    }
    write_jsonl(dataset_path, [dataset_row])
    return dataset_path


def build_anchor_payload(provider: str, official_eval: dict) -> dict:
    pass_count = 1 if official_eval.get("task_status") == "pass" else 0
    return {
        "provider": provider,
        "status": "completed",
        "tasks": 1,
        "score": official_eval.get("pass_at_1"),
        "pass_count": pass_count,
    }


def load_baseline_payload() -> tuple[dict, dict]:
    poc = read_json(POC_EVIDENCE_FILE)
    if not poc:
        raise FileNotFoundError(f"BigCodeBench PoC evidence missing: {POC_EVIDENCE_FILE}")
    official_eval = poc["official_eval"]
    return build_anchor_payload("bigcodebench", official_eval), poc


def copy_learned_state(source_run_dir: Path, run_dir: Path) -> Path:
    source_state = source_run_dir / "campaign-state"
    if not source_state.exists():
        raise FileNotFoundError(f"Learned state missing: {source_state}")
    target_state = run_dir / "learned-state"
    shutil.copytree(source_state, target_state)
    return target_state


def update_growth_run_anchor(growth_run_dir: Path, baseline_payload: dict, final_payload: dict):
    anchor_dir = growth_run_dir / "external-anchor"
    anchor_dir.mkdir(parents=True, exist_ok=True)
    write_json(anchor_dir / "baseline.json", baseline_payload)
    write_json(anchor_dir / "final.json", final_payload)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="bigcodebench-final-anchor-v1")
    parser.add_argument("--growth-run-id", default="growth-v1")
    parser.add_argument("--timeout", type=int, default=20)
    args = parser.parse_args()

    task = read_json(TASK_FILE)
    if not task:
        raise FileNotFoundError(f"Task definition missing: {TASK_FILE}")

    growth_run_dir = RESULTS_ROOT / args.growth_run_id
    if not growth_run_dir.exists():
        raise FileNotFoundError(f"Growth run not found: {growth_run_dir}")

    started_at = utc_now()
    run_dir = RESULTS_ROOT / args.run_id
    ensure_fresh_run_dir(run_dir)
    (run_dir / "external-anchor").mkdir(parents=True, exist_ok=True)

    baseline_payload, baseline_evidence = load_baseline_payload()
    learned_state_root = copy_learned_state(growth_run_dir, run_dir)
    spec_path, base_dir = materialize_task(task)
    dataset_path = write_override_dataset(task, run_dir)

    ensure_adapter_installed()
    lane_dir = run_dir / "learning" / "task-19-files-zip"
    result = run_spec_task(
        spec_path=spec_path,
        task_name="bigcodebench-task-19-files-zip-final-anchor",
        lane="learning",
        lane_dir=lane_dir,
        state_root=learned_state_root,
        timeout_min=args.timeout,
        task_id=task["source"]["task_id"],
        base_dir=base_dir,
        extra_result={"run_id": args.run_id, "external_anchor": "bigcodebench"},
    )
    if not result["success"]:
        raise RuntimeError(f"Phage task execution failed: {result.get('error')}")

    phage_samples = run_dir / "phage-samples.jsonl"
    write_jsonl(
        phage_samples,
        [{"task_id": task["source"]["task_id"], "solution": read_candidate_code(lane_dir)}],
    )
    eval_path, pass_path = run_docker_eval(run_dir, dataset_path, phage_samples)
    official_eval = parse_eval(task["source"]["task_id"], eval_path, pass_path)
    final_payload = build_anchor_payload("bigcodebench", official_eval)

    update_growth_run_anchor(growth_run_dir, baseline_payload, final_payload)

    sys.path.insert(0, str(REPO_ROOT / "report"))
    from generate_growth import regenerate_growth_outputs  # noqa: E402

    growth_evidence = regenerate_growth_outputs(growth_run_dir)

    completed_at = utc_now()
    summary = {
        "schema_version": "1.0",
        "run_id": args.run_id,
        "growth_run_id": args.growth_run_id,
        "started_at": started_at,
        "completed_at": completed_at,
        "status": "pass" if official_eval.get("task_status") == "pass" else "fail",
        "task": {
            "dataset": task["source"]["dataset"],
            "version": task["source"]["version"],
            "split": task["source"]["split"],
            "subset": task["source"]["subset"],
            "task_id": task["source"]["task_id"],
            "entry_point": task["entry_point"],
        },
        "preflight": {
            "docker_image": DOCKER_IMAGE,
            "baseline_source": str(POC_EVIDENCE_FILE.relative_to(REPO_ROOT)),
        },
        "baseline_evidence": baseline_evidence["official_eval"],
        "phage_result": result,
        "official_eval": official_eval,
        "anchor_payloads": {
            "baseline": baseline_payload,
            "final": final_payload,
        },
        "growth_summary_after_update": growth_evidence["summary"],
        "artifacts": {
            "run_dir": str(run_dir),
            "spec_path": str(spec_path),
            "phage_samples": str(phage_samples),
            "phage_eval_results": str(eval_path),
            "phage_pass_at_k": str(pass_path),
            "lane_dir": str(lane_dir),
            "growth_external_anchor_dir": str(growth_run_dir / "external-anchor"),
            "growth_evidence_file": str(REPO_ROOT / "results" / "evidence" / "100-run-growth.json"),
        },
    }
    write_json(EVIDENCE_FILE, summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"BigCodeBench final anchor failed: {exc}", file=sys.stderr)
        raise
