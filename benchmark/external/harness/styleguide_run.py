#!/usr/bin/env python3
"""Style guide benchmark runner — Frozen vs Learning 2-lane execution.

Measures whether accumulated lessons improve style violation detection.
Based on learning_run.py structure.

Usage:
  python styleguide_run.py --calibrate   # Pilot corpus, Frozen only
  python styleguide_run.py --full        # Full corpus, both lanes
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

# --- Configuration ---

IMPLEMENTATION_MODEL = "claude-sonnet-4-6"
TASK_TIMEOUT_SEC = 120  # 2 minutes per task (style fixes are fast)

TASK_PROMPT_TEMPLATE = """\
The following Python file contains a style violation detected by pylint rule {rule_id} ({symbol}).

Rule description: {description}

Fix the violation so that running `pylint --disable=all --enable={rule_id} {filename}` produces zero messages.
Make only the minimal change needed. Do not rewrite the entire file.

```python
{code}
```

Output only the corrected Python code, no explanations or markdown fences.
"""

LEARNING_PREFIX_TEMPLATE = """\
Before starting, review these lessons from prior style fixes:

{lessons}

Apply any relevant lessons to this task.
---
"""

LESSON_EXTRACTION_PROMPT = """\
You just fixed a style violation. Summarize what you learned.

Rule: {rule_id} ({symbol}) - {description}
Taxonomy category: {taxonomy}
Result: {result}

Original code:
```python
{original_code}
```

Fixed code:
```python
{fixed_code}
```

Respond in exactly this format (3 lines only):
Category: {taxonomy}
What happened: <1-2 sentences about the violation>
Lesson: <1-2 sentences, imperative, what to do next time>
"""


def get_corpus_dir():
    return Path(__file__).parent.parent / "styleguide_corpus"


def get_results_dir():
    return Path(__file__).parent.parent / "styleguide_results"


def load_corpus(corpus_dir: Path) -> list:
    """Load rules and violation files from corpus."""
    rules_file = corpus_dir / "rules.json"
    if not rules_file.exists():
        print(f"ERROR: {rules_file} not found. Run generate_styleguide_corpus.py first.")
        sys.exit(1)

    rules = json.loads(rules_file.read_text(encoding="utf-8"))
    tasks = []

    for rule in rules:
        violations_dir = corpus_dir / "violations" / rule["rule_id"]
        if not violations_dir.exists():
            continue
        for vfile in sorted(violations_dir.glob("v*.py")):
            if "_meta" in vfile.name:
                continue
            vi = int(vfile.stem.replace("v", ""))
            code = vfile.read_text(encoding="utf-8")
            tasks.append({
                "rule": rule,
                "violation_index": vi,
                "code": code,
                "file_path": str(vfile),
            })

    return tasks


def build_task_order(tasks: list) -> list:
    """Interleave rules: R1v1, R2v1, ... R10v1, R1v2, R2v2, ..."""
    by_vi = {}
    for t in tasks:
        vi = t["violation_index"]
        by_vi.setdefault(vi, []).append(t)

    ordered = []
    for vi in sorted(by_vi.keys()):
        # Sort by rule_id within each violation index
        by_vi[vi].sort(key=lambda x: x["rule"]["rule_id"])
        ordered.extend(by_vi[vi])

    return ordered


def run_fix_with_claude(prompt: str, timeout: int = TASK_TIMEOUT_SEC) -> str:
    """Call Claude to fix a style violation. Returns fixed code."""
    try:
        result = subprocess.run(
            ["claude", "-p", prompt, "--output-format", "text"],
            capture_output=True, text=True, timeout=timeout,
            env={**os.environ, "CLAUDE_MODEL": IMPLEMENTATION_MODEL},
        )
        output = result.stdout.strip()
        # Strip markdown fences if present
        if output.startswith("```python"):
            output = output[len("```python"):].strip()
        if output.startswith("```"):
            output = output[3:].strip()
        if output.endswith("```"):
            output = output[:-3].strip()
        return output
    except subprocess.TimeoutExpired:
        return ""
    except FileNotFoundError:
        print("ERROR: claude CLI not found in PATH")
        sys.exit(1)


def extract_lesson(task: dict, result: str, original_code: str,
                   fixed_code: str) -> str:
    """Extract a structured lesson from the fix result."""
    prompt = LESSON_EXTRACTION_PROMPT.format(
        rule_id=task["rule"]["rule_id"],
        symbol=task["rule"]["symbol"],
        description=task["rule"]["description"],
        taxonomy=task["rule"]["taxonomy"],
        result=result,
        original_code=original_code[:500],
        fixed_code=fixed_code[:500],
    )
    try:
        result = subprocess.run(
            ["claude", "-p", prompt, "--output-format", "text"],
            capture_output=True, text=True, timeout=60,
            env={**os.environ, "CLAUDE_MODEL": IMPLEMENTATION_MODEL},
        )
        return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return f"Category: {task['rule']['taxonomy']}\nWhat happened: Fix attempted\nLesson: Check for {task['rule']['symbol']}"


def score_fix(fixed_code: str, rule: dict, tmp_dir: Path) -> bool:
    """Score a fix using pylint. Returns True if violation is resolved."""
    if not fixed_code.strip():
        return False

    tmp_file = tmp_dir / "scored_fix.py"
    tmp_file.write_text(fixed_code, encoding="utf-8")

    try:
        result = subprocess.run(
            ["pylint", *rule["pylint_args"], "--score=no", str(tmp_file)],
            capture_output=True, text=True, timeout=30,
        )
        # Check for target rule violations
        target_msgs = [
            line for line in result.stdout.strip().split("\n")
            if line.strip() and rule["rule_id"].lower() in line.lower()
        ]
        return len(target_msgs) == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def run_lane(tasks: list, lane: str, results_dir: Path,
             tmp_dir: Path) -> dict:
    """Run one lane (frozen or learning) through all tasks."""
    accumulated_lessons = []
    results = {
        "lane": lane,
        "passes": [],
        "cumulative_rate": [],
        "total_pass": 0,
    }
    if lane == "learning":
        results["lessons_accumulated"] = []

    total_pass = 0
    for i, task in enumerate(tasks):
        rule = task["rule"]
        task_id = f"{rule['rule_id']}_v{task['violation_index']}"
        print(f"  [{lane}] {i+1}/{len(tasks)} {task_id}...", end=" ")

        # Build prompt
        prompt = TASK_PROMPT_TEMPLATE.format(
            rule_id=rule["rule_id"],
            symbol=rule["symbol"],
            description=rule["description"],
            filename="code.py",
            code=task["code"],
        )

        # Inject lessons for learning lane
        if lane == "learning" and accumulated_lessons:
            lessons_text = "\n".join(
                f"- {lesson}" for lesson in accumulated_lessons[-10:]  # Last 10
            )
            prefix = LEARNING_PREFIX_TEMPLATE.format(lessons=lessons_text)
            prompt = prefix + prompt

        if lane == "learning":
            results["lessons_accumulated"].append(len(accumulated_lessons))

        # Execute fix
        fixed_code = run_fix_with_claude(prompt)

        # Score
        passed = score_fix(fixed_code, rule, tmp_dir)
        result_str = "PASS" if passed else "FAIL"
        print(result_str)

        results["passes"].append(1 if passed else 0)
        if passed:
            total_pass += 1
        results["cumulative_rate"].append(
            round(total_pass / (i + 1) * 100, 1)
        )

        # Extract lesson for learning lane
        if lane == "learning":
            lesson = extract_lesson(task, result_str, task["code"], fixed_code)
            accumulated_lessons.append(lesson)

        # Save per-task result
        task_result_dir = results_dir / lane / task_id
        task_result_dir.mkdir(parents=True, exist_ok=True)
        (task_result_dir / "original.py").write_text(task["code"], encoding="utf-8")
        if fixed_code:
            (task_result_dir / "fixed.py").write_text(fixed_code, encoding="utf-8")
        (task_result_dir / "result.json").write_text(json.dumps({
            "task_id": task_id,
            "rule_id": rule["rule_id"],
            "violation_index": task["violation_index"],
            "passed": passed,
            "lane": lane,
            "lessons_injected": len(accumulated_lessons) - 1 if lane == "learning" else 0,
        }, indent=2), encoding="utf-8")

    results["total_pass"] = total_pass
    return results


def main():
    parser = argparse.ArgumentParser(description="Style guide benchmark runner")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--calibrate", action="store_true",
                      help="Run Frozen lane only on pilot corpus (baseline measurement)")
    mode.add_argument("--full", action="store_true",
                      help="Run both lanes on full corpus")
    parser.add_argument("--frozen-only", action="store_true",
                        help="Run Frozen lane only (skip Learning)")
    args = parser.parse_args()

    corpus_dir = get_corpus_dir()
    results_dir = get_results_dir()

    # Load tasks
    tasks = load_corpus(corpus_dir)
    if not tasks:
        print("ERROR: No tasks found in corpus. Run generate_styleguide_corpus.py first.")
        sys.exit(1)

    # Order tasks
    ordered_tasks = build_task_order(tasks)

    print(f"Loaded {len(ordered_tasks)} tasks from {corpus_dir}")
    print(f"Results will be saved to {results_dir}")

    # Clear previous results
    if results_dir.exists():
        shutil.rmtree(results_dir)
    results_dir.mkdir(parents=True)

    # Temp dir for pylint scoring
    tmp_dir = Path(tempfile.mkdtemp(prefix="styleguide_score_"))

    run_start = datetime.now(timezone.utc)

    # Run Frozen lane
    print(f"\n=== Frozen Lane ({len(ordered_tasks)} tasks) ===")
    frozen_results = run_lane(ordered_tasks, "frozen", results_dir, tmp_dir)

    # Run Learning lane (unless calibrate or frozen-only)
    learning_results = None
    if not args.calibrate and not args.frozen_only:
        print(f"\n=== Learning Lane ({len(ordered_tasks)} tasks) ===")
        learning_results = run_lane(ordered_tasks, "learning", results_dir, tmp_dir)

    run_end = datetime.now(timezone.utc)

    # Build learning_curve.json (compatible format)
    curve = {
        "generated": run_end.isoformat(),
        "groups": {
            "all": {
                "task_count": len(ordered_tasks),
                "frozen": frozen_results,
            }
        },
        "aggregate": {
            "frozen_rate": round(frozen_results["total_pass"] / len(ordered_tasks) * 100, 1),
        },
        "run_start": run_start.isoformat(),
        "run_end": run_end.isoformat(),
        "mode": "calibrate" if args.calibrate else "full",
    }

    if learning_results:
        curve["groups"]["all"]["learning"] = learning_results
        curve["aggregate"]["learning_rate"] = round(
            learning_results["total_pass"] / len(ordered_tasks) * 100, 1
        )
        curve["aggregate"]["delta_pp"] = round(
            curve["aggregate"]["learning_rate"] - curve["aggregate"]["frozen_rate"], 1
        )

    curve_file = results_dir / "learning_curve.json"
    curve_file.write_text(json.dumps(curve, indent=2), encoding="utf-8")

    # Summary
    print(f"\n{'='*50}")
    print(f"Frozen:   {frozen_results['total_pass']}/{len(ordered_tasks)} = {curve['aggregate']['frozen_rate']}%")
    if learning_results:
        print(f"Learning: {learning_results['total_pass']}/{len(ordered_tasks)} = {curve['aggregate']['learning_rate']}%")
        print(f"Delta:    {curve['aggregate']['delta_pp']:+.1f}pp")
    print(f"Results:  {results_dir}")
    print(f"Curve:    {curve_file}")


if __name__ == "__main__":
    main()
