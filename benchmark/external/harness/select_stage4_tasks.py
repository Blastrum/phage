#!/usr/bin/env python3
"""
Select Stage 4 tasks for the learning accumulation benchmark.

Groups tasks by repository to create category-coherent sequences.
Uses the same deterministic hash-based selection as select_tasks.py.

Groups:
  1. Django (5 tasks)  — ORM / migration / query patterns
  2. Sympy (5 tasks)   — symbolic math / expression handling
  3. Sphinx (5 tasks)  — documentation tooling / extension API

Pilot: first task from each group (3 tasks total).
"""

import hashlib
import json
import sys
from pathlib import Path

SEED = 20260405  # Stage 4 seed (different from Stage 2's 20260403)
TASKS_PER_GROUP = 5

# Repos for Stage 4 groups
GROUPS = {
    "django": "django/django",
    "sympy": "sympy/sympy",
    "sphinx": "sphinx-doc/sphinx",
}


def hash_score(instance_id: str, seed: int) -> float:
    """Deterministic score in [0, 1) for sorting."""
    h = hashlib.sha256(f"{seed}:{instance_id}".encode()).hexdigest()
    return int(h[:16], 16) / (1 << 64)


def main():
    base = Path(__file__).resolve().parent.parent

    # Load Stage 2 tasks (to exclude)
    stage2_path = base / "task_manifest_stage2_full.json"
    with open(stage2_path) as f:
        stage2_data = json.load(f)
    stage2_ids = set(stage2_data["tasks"])

    # Load all SWE-bench Verified instances
    cache_path = base / "swebench_verified_cache.json"
    with open(cache_path) as f:
        all_instances = json.load(f)

    manifest = {
        "seed": SEED,
        "stage": 4,
        "description": "Learning accumulation benchmark — 3 groups × 5 tasks",
        "groups": {},
        "pilot": [],
        "all_tasks": [],
    }

    for group_name, repo in GROUPS.items():
        # Filter: same repo, not in Stage 2
        candidates = []
        for inst in all_instances:
            if inst["repo"] != repo:
                continue
            if inst["instance_id"] in stage2_ids:
                continue
            candidates.append(inst["instance_id"])

        # Sort by deterministic hash
        candidates.sort(key=lambda iid: hash_score(iid, SEED))

        selected = candidates[:TASKS_PER_GROUP]
        manifest["groups"][group_name] = {
            "repo": repo,
            "tasks": selected,
            "count": len(selected),
        }
        manifest["all_tasks"].extend(selected)
        if selected:
            manifest["pilot"].append(selected[0])

        print(f"Group {group_name} ({repo}): {len(selected)} tasks selected")
        for i, tid in enumerate(selected):
            marker = " [PILOT]" if i == 0 else ""
            print(f"  {i+1}. {tid}{marker}")

    manifest["total_tasks"] = len(manifest["all_tasks"])
    manifest["pilot_count"] = len(manifest["pilot"])

    # Write manifest
    out_path = base / "task_manifest_stage4.json"
    with open(out_path, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nWrote {out_path} ({manifest['total_tasks']} tasks, "
          f"{manifest['pilot_count']} pilot)")


if __name__ == "__main__":
    main()
