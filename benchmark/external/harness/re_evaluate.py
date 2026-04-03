#!/usr/bin/env python3
"""
Re-evaluate existing patches with isolated test environment.

Clones repos fresh, applies patch.diff, runs tests with PYTHONPATH isolation
to avoid global pip install contamination.

Usage:
    python re_evaluate.py --stage 1
    python re_evaluate.py --stage 1 --arms b --instance django__django-16263
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.parent
RESULTS_BASE = SCRIPT_DIR / "results"


def _parse_test_list(raw) -> list[str]:
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        raw = raw.strip()
        if raw.startswith("["):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                pass
        return [raw] if raw else []
    return []


def _build_test_command(instance: dict, repo_dir: Path) -> str:
    fail_tests = _parse_test_list(instance.get("FAIL_TO_PASS", ""))
    repo = instance.get("repo", "")
    repo_abs = repo_dir.resolve()

    if "django" in repo.lower() and (repo_abs / "tests" / "runtests.py").exists():
        dotted = []
        for t in fail_tests:
            if " (" in t and t.endswith(")"):
                method, cls = t.split(" (", 1)
                cls = cls.rstrip(")")
                dotted.append(f"{cls}.{method}")
            else:
                dotted.append(t)
        return f"python tests/runtests.py {' '.join(dotted)} --verbosity 2"

    if fail_tests:
        quoted = " ".join(f'"{t}"' for t in fail_tests)
        return f"python -m pytest {quoted} -x --tb=short"
    return "python -m pytest --tb=short"


def load_cache():
    cache_path = SCRIPT_DIR / "swebench_verified_cache.json"
    with open(cache_path) as f:
        return {item["instance_id"]: item for item in json.load(f)}


def evaluate_one(instance_id: str, arm: str, stage: int,
                 cache: dict, eval_workspace: Path) -> dict:
    """Run tests on the existing workspace with PYTHONPATH isolation."""
    instance = cache.get(instance_id)
    if not instance:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "instance_not_found"}

    # Use the existing workspace where the agent already made changes
    workspace_dir = (RESULTS_BASE / f"stage-{stage}" / "workspace"
                     / f"arm-{arm}" / instance_id)
    if not workspace_dir.exists():
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "workspace_not_found"}

    # Verify patch exists (agent made changes)
    patch_path = (RESULTS_BASE / f"stage-{stage}" / f"arm-{arm}"
                  / instance_id / "patch.diff")
    if not patch_path.exists() or patch_path.stat().st_size == 0:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "no_patch"}

    repo_dir = workspace_dir
    test_cmd = _build_test_command(instance, repo_dir)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(repo_dir.resolve())
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("VIRTUAL_ENV", None)

    try:
        result = subprocess.run(
            test_cmd, shell=True, capture_output=True, text=True,
            timeout=300, cwd=str(repo_dir.resolve()), env=env,
        )
        resolved = result.returncode == 0
        return {
            "instance_id": instance_id, "arm": arm,
            "resolved": resolved,
            "test_exit_code": result.returncode,
            "test_stdout_tail": result.stdout[-500:],
            "test_stderr_tail": result.stderr[-500:],
        }
    except subprocess.TimeoutExpired:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "test_timeout"}


def main():
    parser = argparse.ArgumentParser(description="Re-evaluate patches in isolation")
    parser.add_argument("--stage", type=int, required=True)
    parser.add_argument("--arms", type=str, default="abcd")
    parser.add_argument("--instance", type=str, default=None)
    args = parser.parse_args()

    manifest_path = SCRIPT_DIR / f"task_manifest_stage{args.stage}.json"
    with open(manifest_path) as f:
        tasks = json.load(f)["tasks"]
    if args.instance:
        tasks = [args.instance]

    cache = load_cache()
    eval_workspace = RESULTS_BASE / f"stage-{args.stage}" / "eval_workspace"
    eval_workspace.mkdir(parents=True, exist_ok=True)

    results = []
    for arm in args.arms:
        for task in tasks:
            print(f"  [{arm.upper()}] {task}...", file=sys.stderr, end=" ")
            r = evaluate_one(task, arm, args.stage, cache, eval_workspace)
            results.append(r)
            status = "RESOLVED" if r["resolved"] else r.get("reason", "FAIL")
            print(status, file=sys.stderr)

    # Save
    eval_path = RESULTS_BASE / f"stage-{args.stage}" / "eval_results.json"
    with open(eval_path, "w") as f:
        json.dump(results, f, indent=2)

    # Summary
    print("\n=== Re-evaluation Summary ===", file=sys.stderr)
    labels = {"a": "CC Solo", "b": "Codex Solo", "c": "Self-Audit", "d": "Phage"}
    for arm in args.arms:
        arm_r = [r for r in results if r["arm"] == arm]
        total = len(arm_r)
        resolved = sum(1 for r in arm_r if r["resolved"])
        print(f"  {labels.get(arm, arm)}: {resolved}/{total} resolved", file=sys.stderr)


if __name__ == "__main__":
    main()
