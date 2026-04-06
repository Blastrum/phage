#!/usr/bin/env python3
"""
Deterministic task selection for Phage external benchmark.
Selects SWE-bench Verified instances using a fixed seed hash.

Usage:
    python select_tasks.py --stage 0          # 5 pilot tasks
    python select_tasks.py --stage 1          # 15 preview tasks
    python select_tasks.py --stage 2          # 50 main tasks (superset of stage 1)
    python select_tasks.py --stage 3          # 75 main + 25 anchor
    python select_tasks.py --list-all         # dump all 500 Verified IDs
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

SEED = 20260403
# Proportional cap: no repo exceeds 40% of selected set.
# SWE-bench Verified has 12 repos, django=46% of total.
# This ensures django representation without domination.
MAX_REPO_FRACTION = 0.40

STAGE_SIZES = {
    0: 5,    # pilot
    1: 15,   # preview (superset of pilot)
    2: 50,   # main (superset of preview)
    3: 100,  # 75 main + 25 anchor
}


def deterministic_hash(instance_id: str, seed: int) -> int:
    h = hashlib.sha256(f"{seed}:{instance_id}".encode()).hexdigest()
    return int(h[:16], 16)


def select_instances(all_ids: list[str], n: int, seed: int) -> list[str]:
    scored = [(deterministic_hash(iid, seed), iid) for iid in all_ids]
    scored.sort()

    selected = []
    repo_count: Counter = Counter()
    max_per_repo = max(2, int(n * MAX_REPO_FRACTION))

    for _, iid in scored:
        repo = iid.rsplit("-", 1)[0].replace("__", "/")
        if repo_count[repo] >= max_per_repo:
            continue
        selected.append(iid)
        repo_count[repo] += 1
        if len(selected) >= n:
            break

    return selected


def load_verified_ids() -> list[str]:
    cache_path = Path(__file__).parent / "swebench_verified_ids.json"

    if cache_path.exists():
        with open(cache_path) as f:
            return json.load(f)

    try:
        from datasets import load_dataset
        ds = load_dataset("SWE-bench/SWE-bench_Verified", split="test")
        ids = sorted([item["instance_id"] for item in ds])
        with open(cache_path, "w") as f:
            json.dump(ids, f, indent=2)
        print(f"Cached {len(ids)} Verified instance IDs to {cache_path}",
              file=sys.stderr)
        return ids
    except ImportError:
        print("ERROR: 'datasets' package not installed.", file=sys.stderr)
        print("Run: pip install datasets", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Select SWE-bench Verified tasks")
    parser.add_argument("--stage", type=int, choices=[0, 1, 2, 3],
                        help="Stage to select tasks for")
    parser.add_argument("--list-all", action="store_true",
                        help="List all Verified instance IDs")
    parser.add_argument("--output", type=str, default=None,
                        help="Output JSON file path")
    args = parser.parse_args()

    all_ids = load_verified_ids()

    if args.list_all:
        for iid in all_ids:
            print(iid)
        return

    if args.stage is None:
        parser.error("--stage or --list-all required")

    n = STAGE_SIZES[args.stage]
    selected = select_instances(all_ids, n, SEED)

    if args.stage == 3:
        main_set = selected[:75]
        anchor_set = selected[75:100]
        result = {
            "seed": SEED,
            "stage": 3,
            "max_per_repo": MAX_REPO_FRACTION,
            "main": main_set,
            "main_count": len(main_set),
            "anchor": anchor_set,
            "anchor_count": len(anchor_set),
        }
    else:
        result = {
            "seed": SEED,
            "stage": args.stage,
            "max_per_repo": MAX_REPO_FRACTION,
            "tasks": selected,
            "count": len(selected),
        }

    output = json.dumps(result, indent=2)

    if args.output:
        Path(args.output).write_text(output)
        print(f"Wrote {len(selected)} tasks to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
