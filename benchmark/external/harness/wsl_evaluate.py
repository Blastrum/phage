#!/usr/bin/env python3
"""
Re-evaluate patches using WSL2 Ubuntu (Python 3.12) for compatibility.

Windows Python 3.13 breaks many SWE-bench projects (cgi removed, types.Union
missing). WSL2's Python 3.12 avoids these issues.

Usage:
    python wsl_evaluate.py --stage 1
    python wsl_evaluate.py --stage 1 --arms bd
    python wsl_evaluate.py --stage 1 --instance django__django-16263 --arms a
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


def _build_test_command(instance: dict, wsl_repo_path: str) -> str:
    """Build test command for WSL execution."""
    fail_tests = _parse_test_list(instance.get("FAIL_TO_PASS", ""))
    repo = instance.get("repo", "")

    # Django: use runtests.py
    if "django" in repo.lower():
        dotted = []
        for t in fail_tests:
            if " (" in t and t.endswith(")"):
                method, cls = t.split(" (", 1)
                cls = cls.rstrip(")")
                dotted.append(f"{cls}.{method}")
            else:
                dotted.append(t)
        return f"cd {wsl_repo_path} && python3 tests/runtests.py {' '.join(dotted)} --verbosity 2"

    # Default: pytest
    if fail_tests:
        quoted = " ".join(f'"{t}"' for t in fail_tests)
        return f"cd {wsl_repo_path} && python3 -m pytest {quoted} -x --tb=short"
    return f"cd {wsl_repo_path} && python3 -m pytest --tb=short"


def win_to_wsl(path: str) -> str:
    """Convert Windows path to WSL path."""
    p = str(path).replace("\\", "/")
    if len(p) > 2 and p[1] == ":":
        return f"/mnt/{p[0].lower()}/{p[3:]}"
    return p


def load_cache() -> dict:
    cache_path = SCRIPT_DIR / "swebench_verified_cache.json"
    with open(cache_path) as f:
        return {item["instance_id"]: item for item in json.load(f)}


def evaluate_one(instance_id: str, arm: str, stage: int, cache: dict) -> dict:
    """Evaluate a single patch in WSL2."""
    instance = cache.get(instance_id)
    if not instance:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "instance_not_found"}

    # Check workspace exists
    workspace = RESULTS_BASE / f"stage-{stage}" / "workspace" / f"arm-{arm}" / instance_id
    if not workspace.exists():
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "workspace_not_found"}

    # Check patch exists
    patch = RESULTS_BASE / f"stage-{stage}" / f"arm-{arm}" / instance_id / "patch.diff"
    if not patch.exists() or patch.stat().st_size == 0:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "no_patch"}

    wsl_repo = win_to_wsl(str(workspace.resolve()))
    test_cmd = _build_test_command(instance, wsl_repo)

    # Activate venv for dependencies, set PYTHONPATH to workspace
    full_cmd = (
        f'source ~/swebench-env/bin/activate && '
        f'export PYTHONPATH="{wsl_repo}" && '
        f'export PYTHONDONTWRITEBYTECODE=1 && '
        f'{test_cmd}'
    )

    try:
        result = subprocess.run(
            ["wsl", "-d", "Ubuntu", "--", "bash", "-c", full_cmd],
            capture_output=True, text=True, timeout=300,
            encoding="utf-8", errors="replace",
        )
        resolved = result.returncode == 0
        return {
            "instance_id": instance_id, "arm": arm,
            "resolved": resolved,
            "test_exit_code": result.returncode,
            "test_stdout_tail": result.stdout[-500:] if result.stdout else "",
            "test_stderr_tail": result.stderr[-500:] if result.stderr else "",
        }
    except subprocess.TimeoutExpired:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": "test_timeout"}
    except Exception as e:
        return {"instance_id": instance_id, "arm": arm,
                "resolved": False, "reason": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Evaluate patches via WSL2 Python 3.12")
    parser.add_argument("--stage", type=int, required=True)
    parser.add_argument("--arms", type=str, default="abcd")
    parser.add_argument("--instance", type=str, default=None)
    args = parser.parse_args()

    manifest = SCRIPT_DIR / f"task_manifest_stage{args.stage}.json"
    with open(manifest) as f:
        tasks = json.load(f)["tasks"]
    if args.instance:
        tasks = [args.instance]

    cache = load_cache()
    results = []

    for arm in args.arms:
        for task in tasks:
            print(f"  [{arm.upper()}] {task}...", file=sys.stderr, end=" ", flush=True)
            r = evaluate_one(task, arm, args.stage, cache)
            results.append(r)
            status = "RESOLVED" if r["resolved"] else r.get("reason", "FAIL")
            print(status, file=sys.stderr, flush=True)

    # Save
    eval_path = RESULTS_BASE / f"stage-{args.stage}" / "wsl_eval_results.json"
    with open(eval_path, "w") as f:
        json.dump(results, f, indent=2)

    # Summary
    labels = {"a": "CC Solo", "b": "Codex Solo", "c": "Self-Audit", "d": "Phage"}
    print("\n=== WSL2 Evaluation Summary ===", file=sys.stderr)
    for arm in args.arms:
        arm_r = [r for r in results if r["arm"] == arm]
        total = len(arm_r)
        resolved = sum(1 for r in arm_r if r["resolved"])
        print(f"  {labels.get(arm, arm)}: {resolved}/{total} resolved", file=sys.stderr)


if __name__ == "__main__":
    main()
