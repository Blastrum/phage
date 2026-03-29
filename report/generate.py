#!/usr/bin/env python3
"""
TwoPass Report Generator

Reads Twin Run results and generates a visual comparison report.

Usage:
  python generate.py <run_dir>
  python generate.py results/runs/20260329-230000
"""

import json
import sys
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_results(run_dir: Path) -> dict:
    """Load results.json from a run directory."""
    results_file = run_dir / "results.json"
    if not results_file.exists():
        print(f"Error: {results_file} not found", file=sys.stderr)
        sys.exit(1)
    return json.loads(results_file.read_text(encoding="utf-8"))


def generate_metrics_json(results: dict, output_dir: Path):
    """Generate the public metrics.json for results/latest/."""
    frozen_tasks = [r for r in results["task_results"] if r["lane"] == "frozen"]
    learning_tasks = [r for r in results["task_results"] if r["lane"] == "learning"]

    metrics = {
        "run_id": results["run_id"],
        "timestamp": results.get("completed", results.get("started")),
        "tasks": {},
        "summary": {
            "frozen": {
                "tasks_run": len(frozen_tasks),
                "tasks_succeeded": sum(1 for r in frozen_tasks if r["success"]),
                "total_duration_seconds": sum(r["duration_seconds"] or 0 for r in frozen_tasks),
            },
            "learning": {
                "tasks_run": len(learning_tasks),
                "tasks_succeeded": sum(1 for r in learning_tasks if r["success"]),
                "total_duration_seconds": sum(r["duration_seconds"] or 0 for r in learning_tasks),
            },
        },
    }

    # Per-task comparison
    task_nums = sorted(set(r["task"] for r in results["task_results"]))
    for t in task_nums:
        frozen = next((r for r in frozen_tasks if r["task"] == t), None)
        learning = next((r for r in learning_tasks if r["task"] == t), None)
        metrics["tasks"][f"task-{t}"] = {
            "frozen": {
                "success": frozen["success"] if frozen else None,
                "duration_seconds": frozen["duration_seconds"] if frozen else None,
            },
            "learning": {
                "success": learning["success"] if learning else None,
                "duration_seconds": learning["duration_seconds"] if learning else None,
            },
        }

    out = output_dir / "metrics.json"
    out.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  Generated: {out}")
    return metrics


def generate_timeline(results: dict, output_dir: Path):
    """Generate the learning timeline markdown."""
    learning_tasks = [r for r in results["task_results"]
                      if r["lane"] == "learning"]
    learning_tasks.sort(key=lambda r: r["task"])

    lines = ["# Learning Timeline\n"]
    lines.append(f"Run ID: {results['run_id']}\n")
    lines.append(f"Generated: {datetime.now().isoformat()}\n")

    for r in learning_tasks:
        status = "completed" if r["success"] else "failed"
        duration = r["duration_seconds"] or 0
        lines.append(f"\n## Task {r['task']}: {r['task_name']}")
        lines.append(f"- Status: {status}")
        lines.append(f"- Duration: {duration:.0f}s")

        # Check for learnings file
        task_learnings = Path(r.get("_run_dir", "")) if "_run_dir" in r else None
        lines.append(f"- Lessons: (check .twopass/learnings.md in task output)")

    lines.append("\n---\n")
    lines.append("*Timeline shows the progression of learning accumulation.*")
    lines.append("*Compare with Frozen lane results to see the impact.*")

    out = output_dir / "timeline.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Generated: {out}")


def generate_gallery_index(results: dict, output_dir: Path):
    """Generate a gallery index for side-by-side comparison."""
    gallery_dir = output_dir / "gallery"
    gallery_dir.mkdir(exist_ok=True)

    lines = ["# Twin Run Gallery\n"]
    lines.append("Side-by-side comparison of Frozen vs Learning lanes.\n")

    task_nums = sorted(set(r["task"] for r in results["task_results"]))
    for t in task_nums:
        frozen = next((r for r in results["task_results"]
                        if r["task"] == t and r["lane"] == "frozen"), None)
        learning = next((r for r in results["task_results"]
                          if r["task"] == t and r["lane"] == "learning"), None)

        lines.append(f"\n## Task {t}")
        lines.append(f"| | Frozen | Learning |")
        lines.append(f"|---|---|---|")
        lines.append(f"| Status | {'OK' if frozen and frozen['success'] else 'FAILED'} "
                      f"| {'OK' if learning and learning['success'] else 'FAILED'} |")
        lines.append(f"| Duration | {frozen['duration_seconds']:.0f}s "
                      f"| {learning['duration_seconds']:.0f}s |"
                      if frozen and learning and frozen['duration_seconds'] and learning['duration_seconds']
                      else f"| Duration | — | — |")
        lines.append(f"\n> Screenshots: add task-{t}-frozen.png and task-{t}-learning.png to gallery/")

    out = gallery_dir / "index.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Generated: {out}")


def generate_audit_cards_index(output_dir: Path):
    """Generate a placeholder for audit cards."""
    cards_dir = output_dir / "audit-cards"
    cards_dir.mkdir(exist_ok=True)

    content = """# Codex Audit Cards

Each card shows what the Codex reviewer found during plan and final audits.

## Format

Each card includes:
- Task number and lane
- Verdict: go / revise / block
- Findings: what was caught
- Category: which trap taxonomy category

> Cards are generated from .twopass/ artifacts in each task's output directory.
> After a run, extract findings from review_feedback.md and final_review_feedback.md.
"""
    out = cards_dir / "index.md"
    out.write_text(content, encoding="utf-8")
    print(f"  Generated: {out}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate.py <run_dir>", file=sys.stderr)
        print("  Example: python generate.py ../results/runs/20260329-230000")
        sys.exit(1)

    run_dir = Path(sys.argv[1]).resolve()
    results = load_results(run_dir)

    # Output to results/latest/
    output_dir = REPO_ROOT / "results" / "latest"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"TwoPass Report Generator")
    print(f"Run: {results['run_id']}")
    print(f"Output: {output_dir}\n")

    generate_metrics_json(results, output_dir)
    generate_timeline(results, output_dir)
    generate_gallery_index(results, output_dir)
    generate_audit_cards_index(output_dir)

    print(f"\nReport generation complete.")
    print(f"Browse results at: {output_dir}")


if __name__ == "__main__":
    main()
