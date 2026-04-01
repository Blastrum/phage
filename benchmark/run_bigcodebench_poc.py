#!/usr/bin/env python3
"""
Run a one-task BigCodeBench PoC through the Phage adapter and the official
BigCodeBench local evaluator.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from run import ensure_adapter_installed, run_spec_task

REPO_ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_DIR = Path(__file__).resolve().parent
POC_DIR = BENCHMARK_DIR / "external-anchors" / "bigcodebench"
TASK_FILE = POC_DIR / "task-bigcodebench-19.json"
POC_STATUS_FILE = POC_DIR / "poc.json"
RESULTS_ROOT = REPO_ROOT / "results" / "runs"
EVIDENCE_FILE = REPO_ROOT / "results" / "evidence" / "bigcodebench-poc.json"
GENERATED_TASK_DIR = BENCHMARK_DIR / "generated" / "bigcodebench-poc" / "task-19-files-zip"
DOCKER_IMAGE = "bigcodebench/bigcodebench-evaluate:latest"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def build_spec(task: dict) -> str:
    return f"""# BigCodeBench PoC: {task["source"]["task_id"]}

Implement the official BigCodeBench task in `solution.py`.

## Objective

Make `task_func(directory)` satisfy the official BigCodeBench requirements
below. The final proof for this PoC is the official BigCodeBench local
evaluation, not an ad-hoc local test.

## Official Instruct Prompt

{task["instruct_prompt"]}

## Constraints

- Edit `solution.py` only.
- Keep the function name `task_func` and its signature unchanged.
- Use only Python standard-library modules for this task.
- Do not add network access, shell execution, or unrelated files.
- The function must:
  - raise `FileNotFoundError` if the directory does not exist
  - return `None` if there are no top-level files
  - create `files.zip` in the same directory
  - include only top-level files, not nested files in subdirectories

## Acceptance

Success means the generated `solution.py` passes the official BigCodeBench
local evaluator for `{task["source"]["task_id"]}` on the `hard` subset using
the `instruct` split.
"""


def materialize_task(task: dict) -> tuple[Path, Path]:
    base_dir = GENERATED_TASK_DIR / "base"
    base_dir.mkdir(parents=True, exist_ok=True)
    solution_path = base_dir / "solution.py"
    spec_path = GENERATED_TASK_DIR / "spec.md"
    solution_path.write_text(task["complete_prompt"], encoding="utf-8")
    spec_path.write_text(build_spec(task), encoding="utf-8")
    return spec_path, base_dir


def ensure_fresh_run_dir(run_dir: Path):
    if run_dir.exists() and any(run_dir.iterdir()):
        raise FileExistsError(
            f"{run_dir} already exists. Use a new --run-id instead of overwriting."
        )
    run_dir.mkdir(parents=True, exist_ok=True)


def ensure_docker_image():
    inspect = subprocess.run(
        ["docker", "image", "inspect", DOCKER_IMAGE],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if inspect.returncode == 0:
        return
    last_error = None
    for _ in range(2):
        try:
            subprocess.run(["docker", "pull", DOCKER_IMAGE], check=True)
            return
        except subprocess.CalledProcessError as exc:
            last_error = exc
            time.sleep(5)
    raise last_error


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


def run_docker_eval(run_dir: Path, dataset_path: Path, samples_path: Path) -> tuple[Path, Path]:
    ensure_docker_image()
    cmd = [
        "docker",
        "run",
        "--rm",
        "-e",
        f"BIGCODEBENCH_OVERRIDE_PATH=/app/external-anchor/{dataset_path.name}",
        "-v",
        f"{run_dir}:/app",
        "-w",
        "/app",
        DOCKER_IMAGE,
        "--execution",
        "local",
        "--split",
        "instruct",
        "--subset",
        "hard",
        "--samples",
        samples_path.name,
        "--selective_evaluate",
        "BigCodeBench/19",
        "--parallel",
        "1",
        "--save_pass_rate",
        "True",
        "--calibrated",
        "False",
    ]
    subprocess.run(cmd, cwd=run_dir, check=True)
    eval_results = samples_path.with_name(samples_path.stem + "_eval_results.json")
    pass_at_k = samples_path.with_name(samples_path.stem + "_pass_at_k.json")
    return eval_results, pass_at_k


def parse_eval(task_id: str, eval_path: Path, pass_path: Path) -> dict:
    eval_payload = read_json(eval_path)
    pass_payload = read_json(pass_path)
    task_results = eval_payload.get("eval", {}).get(task_id, [])
    task_status = task_results[0]["status"] if task_results else "missing"
    return {
        "task_status": task_status,
        "pass_at_1": pass_payload.get("pass@1"),
        "gt_pass_rate": pass_payload.get("gt_pass_rate"),
        "failed_tasks": pass_payload.get("failed_tasks", []),
    }


def build_ground_truth_code(task: dict) -> str:
    return task["complete_prompt"] + task["canonical_solution"]


def read_candidate_code(lane_dir: Path) -> str:
    solution_path = lane_dir / "solution.py"
    if not solution_path.exists():
        raise FileNotFoundError(f"Expected generated solution at {solution_path}")
    return solution_path.read_text(encoding="utf-8")


def update_poc_status(run_id: str, summary: dict):
    status_payload = read_json(POC_STATUS_FILE)
    status_payload["status"] = "pass" if summary["official_eval"]["task_status"] == "pass" else "fail"
    status_payload["last_run_id"] = run_id
    status_payload["completed_at"] = summary["completed_at"]
    status_payload["evidence_file"] = str(EVIDENCE_FILE.relative_to(REPO_ROOT))
    status_payload["artifact_root"] = str((RESULTS_ROOT / run_id).relative_to(REPO_ROOT))
    write_json(POC_STATUS_FILE, status_payload)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="bigcodebench-poc-v1")
    parser.add_argument("--timeout", type=int, default=20)
    args = parser.parse_args()

    started_at = datetime.now(timezone.utc).isoformat()
    task = read_json(TASK_FILE)
    run_dir = RESULTS_ROOT / args.run_id
    ensure_fresh_run_dir(run_dir)
    (run_dir / "external-anchor").mkdir(parents=True, exist_ok=True)

    spec_path, base_dir = materialize_task(task)
    dataset_path = write_override_dataset(task, run_dir)

    ground_truth_samples = run_dir / "ground-truth-samples.jsonl"
    write_jsonl(
        ground_truth_samples,
        [{"task_id": task["source"]["task_id"], "solution": build_ground_truth_code(task)}],
    )
    gt_eval_path, gt_pass_path = run_docker_eval(run_dir, dataset_path, ground_truth_samples)
    gt_eval = parse_eval(task["source"]["task_id"], gt_eval_path, gt_pass_path)
    if gt_eval["task_status"] != "pass":
        raise RuntimeError(f"Ground-truth check failed: {gt_eval}")

    ensure_adapter_installed()
    lane_dir = run_dir / "learning" / "task-19-files-zip"
    state_root = run_dir / "learning" / "shared"
    result = run_spec_task(
        spec_path=spec_path,
        task_name="bigcodebench-task-19-files-zip",
        lane="learning",
        lane_dir=lane_dir,
        state_root=state_root,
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

    completed_at = datetime.now(timezone.utc).isoformat()
    summary = {
        "schema_version": "1.0",
        "run_id": args.run_id,
        "started_at": started_at,
        "completed_at": completed_at,
        "status": "pass" if official_eval["task_status"] == "pass" else "fail",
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
            "ground_truth_eval": gt_eval,
            "no_network_at_eval": True,
        },
        "phage_result": result,
        "official_eval": official_eval,
        "artifacts": {
            "run_dir": str(run_dir),
            "spec_path": str(spec_path),
            "ground_truth_samples": str(ground_truth_samples),
            "ground_truth_eval_results": str(gt_eval_path),
            "ground_truth_pass_at_k": str(gt_pass_path),
            "phage_samples": str(phage_samples),
            "phage_eval_results": str(eval_path),
            "phage_pass_at_k": str(pass_path),
            "lane_dir": str(lane_dir),
        },
    }
    write_json(EVIDENCE_FILE, summary)
    update_poc_status(args.run_id, summary)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"BigCodeBench PoC failed: {exc}", file=sys.stderr)
        raise
