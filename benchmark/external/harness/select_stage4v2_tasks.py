#!/usr/bin/env python3
"""
Select Stage 4v2 tasks — pattern-coherent groups for learning benchmark.

Strategy: Group tasks by FAILURE PATTERN (not by repo), so that lessons
from one task directly apply to the next.

Group: "input-edge-case" — code works for normal inputs but fails on
boundary/special values (empty, None, zero, negative, combined queries).
All Django, so the codebase context also carries over.
"""

import json
from pathlib import Path

EXTERNAL_DIR = Path(__file__).resolve().parent.parent

# Load exclusions
with open(EXTERNAL_DIR / "task_manifest_stage2_full.json") as f:
    s2_tasks = set(json.load(f)["tasks"])

# Hand-curated: all share "input edge case not handled" pattern
# Ordered by estimated difficulty (easier first, so early lessons help later)
INPUT_EDGE_CASE_TASKS = [
    # 1. Empty list input → should return empty, not all
    "django__django-11163",
    # 2. None input → should short-circuit, not query DB
    "django__django-11451",
    # 3. Negative value → parsing should handle negative durations
    "django__django-10999",
    # 4. Missing attribute → delete_cookie should preserve samesite
    "django__django-13195",
    # 5. No dependencies → delete() should still clear PK
    "django__django-11179",
]

# Verify none are in Stage 2
for tid in INPUT_EDGE_CASE_TASKS:
    assert tid not in s2_tasks, f"{tid} is in Stage 2!"

manifest = {
    "seed": "manual-pattern-coherent",
    "stage": "4v2",
    "description": "Pattern-coherent learning benchmark: input-edge-case group",
    "hypothesis": "When tasks share a failure pattern (input edge cases not handled), "
                  "Phage learning accumulates useful lessons that improve solve rate "
                  "on later tasks in the same pattern group.",
    "pattern_threshold": 2,
    "groups": {
        "input-edge-case": {
            "pattern": "Code works for normal inputs but fails on boundary/special "
                       "values (empty list, None, negative, missing attribute)",
            "repo": "django/django",
            "tasks": INPUT_EDGE_CASE_TASKS,
            "count": len(INPUT_EDGE_CASE_TASKS),
        },
    },
    "pilot": INPUT_EDGE_CASE_TASKS[:3],
    "all_tasks": INPUT_EDGE_CASE_TASKS,
    "total_tasks": len(INPUT_EDGE_CASE_TASKS),
    "pilot_count": 3,
}

out_path = EXTERNAL_DIR / "task_manifest_stage4v2.json"
with open(out_path, "w") as f:
    json.dump(manifest, f, indent=2)

print(f"Wrote {out_path}")
print(f"Tasks: {len(INPUT_EDGE_CASE_TASKS)}")
print(f"Pilot: {INPUT_EDGE_CASE_TASKS[:3]}")
print(f"Pattern: input-edge-case (all Django)")
for i, tid in enumerate(INPUT_EDGE_CASE_TASKS):
    marker = " [PILOT]" if i < 3 else ""
    print(f"  {i+1}. {tid}{marker}")
