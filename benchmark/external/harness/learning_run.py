#!/usr/bin/env python3
"""
Stage 4: Learning Accumulation Benchmark Runner.

Runs SWE-bench tasks in category-grouped sequences, comparing:
  - Frozen lane:   Phage headless (implement → audit → repair), no learning
  - Learning lane: Same pipeline + lesson extraction → injection into next task

Within each group, tasks run sequentially. Learning lane accumulates
lessons from prior tasks; Frozen lane resets each time.

Usage:
    python learning_run.py                           # Full run (15 tasks)
    python learning_run.py --pilot                   # Pilot only (3 tasks)
    python learning_run.py --group django             # Single group
    python learning_run.py --tasks django__django-16136 sympy__sympy-12489

Outputs:
    results/stage-4/frozen/{instance_id}/    — per-task results
    results/stage-4/learning/{instance_id}/  — per-task results + lessons
    results/stage-4/learning_curve.json      — aggregate learning metrics
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Fix Windows cp932 encoding issues
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Re-use run_arm infrastructure
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adapters"))
from run_arm import (
    load_instance, setup_repo, build_prompt, extract_patch, run_tests,
    run_arm_d, run_claude_with_prompt, SYSTEM_PREFIXES, TASK_TEMPLATE,
    _parse_test_list, _format_test_ids,
)

HARNESS_DIR = Path(__file__).resolve().parent
EXTERNAL_DIR = HARNESS_DIR.parent
RESULTS_DIR = EXTERNAL_DIR / "results" / "stage-4"


# -- Lesson extraction prompt --
LESSON_EXTRACT_PROMPT = """You just attempted to fix a software issue. Analyze the outcome
and write a concise lesson for future similar tasks.

## Task ID
{instance_id}

## Outcome
{outcome}

## Diff applied
```
{diff}
```

## Test output (last 1000 chars)
```
{test_output}
```

## Instructions
Write exactly ONE lesson in this format (no other text):

Category: {{canonical_category from this list: input-validation/boundary, input-validation/type-coercion, input-validation/format, error-handling/silent-failure, error-handling/wrong-exception, error-handling/missing-rollback, test/missing-edge-case, test/wrong-assertion, test/missing-regression, logic/off-by-one, logic/wrong-condition, logic/missing-branch, api/breaking-change, api/wrong-default, api/missing-validation, concurrency/race-condition, concurrency/deadlock, performance/n-plus-one, performance/unnecessary-work, compatibility/version-mismatch, compatibility/platform-specific, refactor/incomplete-rename, refactor/stale-import, plan/underspecified-output, plan/missed-dependency}}
What happened: {{1-2 lines of facts}}
Lesson: {{1-2 lines, imperative, what to do next time}}
"""


# -- Learning-injected prompt template --
LEARNING_PREFIX = """## Lessons from Previous Tasks

You have accumulated the following lessons from solving similar issues
in this repository. Use them to avoid repeating mistakes:

{lessons_text}

---

"""


def extract_lesson(instance_id: str, outcome: str, diff: str,
                   test_output: str, workdir: Path,
                   timeout: int = 120) -> str | None:
    """Use Claude to extract a structured lesson from a task attempt."""
    prompt = LESSON_EXTRACT_PROMPT.format(
        instance_id=instance_id,
        outcome=outcome,
        diff=diff[:4000],
        test_output=test_output[:1000],
    )

    result = run_claude_with_prompt(prompt, workdir, timeout)
    output = result.get("output", "").strip()

    # Validate: must contain "Category:" and "Lesson:"
    if "Category:" in output and "Lesson:" in output:
        return output
    return None


def run_task_with_lessons(instance_id: str, lane: str, lessons: list[str],
                          workdir: Path, outdir: Path,
                          time_cap: int = 30) -> dict:
    """Run a single task, optionally injecting accumulated lessons.

    Args:
        instance_id: SWE-bench instance ID
        lane: "frozen" or "learning"
        lessons: accumulated lesson strings (empty for frozen)
        workdir: workspace for repo cloning
        outdir: output directory for results
        time_cap: time cap in minutes

    Returns:
        dict with metrics + lesson (if extracted)
    """
    task_outdir = outdir / instance_id
    task_outdir.mkdir(parents=True, exist_ok=True)

    instance = load_instance(instance_id)
    repo_dir = setup_repo(instance, workdir)

    timeout_sec = time_cap * 60
    timestamp_start = datetime.now(timezone.utc).isoformat()

    print(f"\n{'='*60}")
    print(f"  [{lane.upper()}] {instance_id}")
    print(f"  Lessons available: {len(lessons)}")
    print(f"  Started: {timestamp_start}")
    print(f"{'='*60}\n")

    result = None
    try:
        if lane == "learning" and lessons:
            # Inject lessons into the prompt for Arm D Step 1
            # We modify the instance temporarily to prepend lessons
            lessons_text = "\n\n".join(
                f"### Lesson {i+1}\n{l}" for i, l in enumerate(lessons)
            )
            learning_prefix = LEARNING_PREFIX.format(lessons_text=lessons_text)
            # Prepend to problem_statement so it's visible in all steps
            original_ps = instance["problem_statement"]
            instance["problem_statement"] = learning_prefix + original_ps
            result = run_arm_d(instance, repo_dir, timeout_sec)
            instance["problem_statement"] = original_ps  # restore
        else:
            result = run_arm_d(instance, repo_dir, timeout_sec)
    except Exception as e:
        print(f"  [CRASH] {lane}/{instance_id}: {e}", file=sys.stderr)
        result = {"output": f"CRASH: {e}", "stderr": str(e),
                  "exit_code": -2, "wall_clock_sec": 0}
    finally:
        # Always save patch
        patch = extract_patch(repo_dir)
        (task_outdir / "patch.diff").write_text(patch, encoding="utf-8")

    # Save output log
    (task_outdir / "output.log").write_text(
        result.get("output", ""), encoding="utf-8")

    # Run tests
    test_result = run_tests(instance, repo_dir)
    test_output = (test_result.get("stdout", "") + "\n" +
                   test_result.get("stderr", ""))
    (task_outdir / "test_output.log").write_text(test_output, encoding="utf-8")

    agent_success = result["exit_code"] == 0 and len(patch.strip()) > 0
    local_pass = test_result["exit_code"] == 0
    outcome = "PASS" if local_pass else "FAIL"

    metrics = {
        "instance_id": instance_id,
        "lane": lane,
        "timestamp_start": timestamp_start,
        "timestamp_end": datetime.now(timezone.utc).isoformat(),
        "wall_clock_sec": round(result.get("wall_clock_sec", 0), 1),
        "agent_exit_code": result["exit_code"],
        "agent_declared_success": agent_success,
        "local_test_pass": local_pass,
        "patch_size_bytes": len(patch.encode()),
        "patch_generated": len(patch.strip()) > 0,
        "timeout": result.get("output", "") == "TIMEOUT",
        "lessons_injected": len(lessons),
        "task_order": None,  # filled by caller
        "group": None,       # filled by caller
    }
    (task_outdir / "metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"  [{lane.upper()}] {instance_id}: {outcome} "
          f"({result.get('wall_clock_sec', 0):.0f}s, "
          f"{len(lessons)} lessons injected)")

    # Extract lesson (learning lane only, for next task)
    lesson = None
    if lane == "learning":
        lesson = extract_lesson(
            instance_id, outcome, patch, test_output, repo_dir)
        if lesson:
            (task_outdir / "lesson.txt").write_text(lesson, encoding="utf-8")
            print(f"  [LESSON] Extracted ({len(lesson)} chars)")
        else:
            print(f"  [LESSON] Extraction failed, skipping")

    return {**metrics, "lesson": lesson}


def run_group(group_name: str, task_ids: list[str],
              workdir: Path, time_cap: int = 30) -> dict:
    """Run a group of tasks on both lanes (frozen, then learning).

    Uses separate workspace subdirectories per lane to avoid Windows
    git pack file locking conflicts when re-cloning the same repo.
    """
    group_results = {
        "group": group_name,
        "task_count": len(task_ids),
        "frozen": [],
        "learning": [],
    }

    # Separate workspaces per lane to avoid git lock conflicts
    frozen_workdir = workdir / "frozen"
    frozen_workdir.mkdir(parents=True, exist_ok=True)
    learning_workdir = workdir / "learning"
    learning_workdir.mkdir(parents=True, exist_ok=True)

    # Run frozen lane first (all tasks, no learning)
    print(f"\n{'#'*60}")
    print(f"  GROUP: {group_name} -- FROZEN LANE ({len(task_ids)} tasks)")
    print(f"{'#'*60}")

    for i, tid in enumerate(task_ids):
        lane_outdir = RESULTS_DIR / "frozen"
        r = run_task_with_lessons(
            tid, "frozen", [], frozen_workdir, lane_outdir, time_cap)
        r["task_order"] = i + 1
        r["group"] = group_name
        group_results["frozen"].append(r)

    # Run learning lane (sequential, accumulating lessons)
    print(f"\n{'#'*60}")
    print(f"  GROUP: {group_name} -- LEARNING LANE ({len(task_ids)} tasks)")
    print(f"{'#'*60}")

    accumulated_lessons: list[str] = []
    for i, tid in enumerate(task_ids):
        lane_outdir = RESULTS_DIR / "learning"
        r = run_task_with_lessons(
            tid, "learning", accumulated_lessons, learning_workdir,
            lane_outdir, time_cap)
        r["task_order"] = i + 1
        r["group"] = group_name
        group_results["learning"].append(r)

        # Accumulate lesson for next task
        if r.get("lesson"):
            accumulated_lessons.append(r["lesson"])

    return group_results


def generate_learning_curve(all_group_results: list[dict]) -> dict:
    """Generate learning curve data from group results."""
    curve = {
        "generated": datetime.now(timezone.utc).isoformat(),
        "groups": {},
        "aggregate": {
            "frozen": {"cumulative_pass": [], "per_task_pass": []},
            "learning": {"cumulative_pass": [], "per_task_pass": []},
        },
    }

    for gr in all_group_results:
        gname = gr["group"]
        frozen_passes = [1 if r["local_test_pass"] else 0
                         for r in gr["frozen"]]
        learning_passes = [1 if r["local_test_pass"] else 0
                           for r in gr["learning"]]

        # Cumulative pass rate at each step
        def cumrate(passes):
            rates = []
            for i in range(len(passes)):
                rates.append(sum(passes[:i+1]) / (i + 1) * 100)
            return rates

        curve["groups"][gname] = {
            "task_count": gr["task_count"],
            "frozen": {
                "passes": frozen_passes,
                "cumulative_rate": cumrate(frozen_passes),
                "total_pass": sum(frozen_passes),
            },
            "learning": {
                "passes": learning_passes,
                "cumulative_rate": cumrate(learning_passes),
                "total_pass": sum(learning_passes),
                "lessons_accumulated": [
                    r.get("lessons_injected", 0) for r in gr["learning"]
                ],
            },
        }

    # Aggregate across all groups
    all_frozen = []
    all_learning = []
    for gr in all_group_results:
        all_frozen.extend(
            1 if r["local_test_pass"] else 0 for r in gr["frozen"])
        all_learning.extend(
            1 if r["local_test_pass"] else 0 for r in gr["learning"])

    def cumrate(passes):
        return [sum(passes[:i+1]) / (i + 1) * 100
                for i in range(len(passes))]

    curve["aggregate"]["frozen"]["per_task_pass"] = all_frozen
    curve["aggregate"]["frozen"]["cumulative_pass"] = cumrate(all_frozen)
    curve["aggregate"]["frozen"]["total"] = sum(all_frozen)
    curve["aggregate"]["learning"]["per_task_pass"] = all_learning
    curve["aggregate"]["learning"]["cumulative_pass"] = cumrate(all_learning)
    curve["aggregate"]["learning"]["total"] = sum(all_learning)

    # Learning advantage
    f_total = sum(all_frozen)
    l_total = sum(all_learning)
    n = len(all_frozen)
    curve["aggregate"]["frozen_rate"] = f_total / n * 100 if n else 0
    curve["aggregate"]["learning_rate"] = l_total / n * 100 if n else 0
    curve["aggregate"]["delta_pp"] = (
        curve["aggregate"]["learning_rate"] -
        curve["aggregate"]["frozen_rate"]
    )

    return curve


def main():
    parser = argparse.ArgumentParser(
        description="Stage 4: Learning Accumulation Benchmark")
    parser.add_argument("--pilot", action="store_true",
                        help="Run pilot only (3 tasks, 1 per group)")
    parser.add_argument("--group", choices=["django", "sympy", "sphinx"],
                        help="Run a single group")
    parser.add_argument("--tasks", nargs="+",
                        help="Run specific task IDs")
    parser.add_argument("--time-cap", type=int, default=30,
                        help="Time cap per task in minutes (default: 30)")
    parser.add_argument("--manifest", type=str,
                        default=str(EXTERNAL_DIR / "task_manifest_stage4.json"),
                        help="Task manifest JSON file")
    parser.add_argument("--workdir", type=str,
                        default=str(RESULTS_DIR / "workspace"),
                        help="Workspace for repo cloning")
    args = parser.parse_args()

    # Load manifest
    manifest_path = Path(args.manifest)
    with open(manifest_path) as f:
        manifest = json.load(f)

    # Determine which tasks to run
    groups_to_run: dict[str, list[str]] = {}
    if args.tasks:
        # Custom task list — put all in a single group
        groups_to_run["custom"] = args.tasks
    elif args.pilot:
        # Use manifest's pilot list if available, else first per group
        if "pilot" in manifest:
            # Put all pilot tasks in a single group (they share a pattern)
            groups_to_run["pilot"] = manifest["pilot"]
        else:
            for gname, gdata in manifest["groups"].items():
                groups_to_run[gname] = [gdata["tasks"][0]]
    elif args.group:
        gdata = manifest["groups"][args.group]
        groups_to_run[args.group] = gdata["tasks"]
    else:
        for gname, gdata in manifest["groups"].items():
            groups_to_run[gname] = gdata["tasks"]

    total_tasks = sum(len(ts) for ts in groups_to_run.values())
    total_runs = total_tasks * 2  # frozen + learning
    print(f"Stage 4: {total_tasks} tasks × 2 lanes = {total_runs} runs")
    print(f"Estimated time: ~{total_runs * args.time_cap} min "
          f"(~{total_runs * args.time_cap / 60:.1f} hours)")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    workdir = Path(args.workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)

    all_results = []
    run_start = datetime.now(timezone.utc).isoformat()

    for gname, task_ids in groups_to_run.items():
        gr = run_group(gname, task_ids, workdir, args.time_cap)
        all_results.append(gr)

    # Generate learning curve
    curve = generate_learning_curve(all_results)
    curve["run_start"] = run_start
    curve["run_end"] = datetime.now(timezone.utc).isoformat()
    curve["time_cap_min"] = args.time_cap
    curve["mode"] = "pilot" if args.pilot else "full"

    curve_path = RESULTS_DIR / "learning_curve.json"
    with open(curve_path, "w") as f:
        json.dump(curve, f, indent=2)

    # Save full results
    results_path = RESULTS_DIR / "all_results.json"
    with open(results_path, "w") as f:
        json.dump(all_results, f, indent=2, default=str)

    # Print summary
    print(f"\n{'='*60}")
    print(f"  Stage 4 Summary")
    print(f"{'='*60}")
    print(f"  Frozen:   {curve['aggregate']['frozen_rate']:.1f}% "
          f"({curve['aggregate']['frozen']['total']}/{total_tasks})")
    print(f"  Learning: {curve['aggregate']['learning_rate']:.1f}% "
          f"({curve['aggregate']['learning']['total']}/{total_tasks})")
    print(f"  Delta:    {curve['aggregate']['delta_pp']:+.1f} pp")
    print()

    for gname in groups_to_run:
        if gname in curve["groups"]:
            g = curve["groups"][gname]
            f_pass = g["frozen"]["total_pass"]
            l_pass = g["learning"]["total_pass"]
            n = g["task_count"]
            print(f"  {gname}: Frozen {f_pass}/{n}, "
                  f"Learning {l_pass}/{n} "
                  f"(delta: {(l_pass - f_pass) / n * 100:+.0f} pp)")

    print(f"\nResults: {RESULTS_DIR}")
    print(f"Learning curve: {curve_path}")


if __name__ == "__main__":
    main()
