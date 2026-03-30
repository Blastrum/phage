#!/usr/bin/env python3
"""
Phage Report Generator

Reads Twin Run results and generates comparison artifacts with all 5 metrics.

Usage:
  python generate.py <run_dir>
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
    """Generate public metrics.json with all 5 benchmark indicators."""
    frozen_tasks = [r for r in results["task_results"] if r["lane"] == "frozen"]
    learning_tasks = [r for r in results["task_results"] if r["lane"] == "learning"]

    def lane_metrics(lane_results):
        checklist_pcts = [r["quality_checklist_pass_pct"] for r in lane_results
                          if r.get("quality_checklist_pass_pct") is not None]
        return {
            "tasks_run": len(lane_results),
            "tasks_succeeded": sum(1 for r in lane_results if r["success"]),
            "total_duration_seconds": sum(r.get("duration_seconds") or 0 for r in lane_results),
            "codex_findings_total": sum(r.get("codex_findings_count", 0) for r in lane_results),
            "rework_cycles_total": sum(r.get("rework_cycles", 0) for r in lane_results),
            "safety_gate_fires_total": sum(r.get("safety_gate_fires", 0) for r in lane_results),
            "quality_checklist_avg_pct": (
                round(sum(checklist_pcts) / len(checklist_pcts), 1)
                if checklist_pcts else None
            ),
        }

    # Per-task comparison
    task_nums = sorted(set(r["task"] for r in results["task_results"]))
    tasks_detail = {}
    for t in task_nums:
        frozen = next((r for r in frozen_tasks if r["task"] == t), {})
        learning = next((r for r in learning_tasks if r["task"] == t), {})
        tasks_detail[f"task-{t}"] = {
            "frozen": {
                "success": frozen.get("success"),
                "duration_seconds": frozen.get("duration_seconds"),
                "codex_plan_verdict": frozen.get("codex_plan_verdict"),
                "codex_final_verdict": frozen.get("codex_final_verdict"),
                "codex_findings_count": frozen.get("codex_findings_count", 0),
                "rework_cycles": frozen.get("rework_cycles", 0),
                "safety_gate_fires": frozen.get("safety_gate_fires", 0),
                "quality_checklist_pass_pct": frozen.get("quality_checklist_pass_pct"),
            },
            "learning": {
                "success": learning.get("success"),
                "duration_seconds": learning.get("duration_seconds"),
                "codex_plan_verdict": learning.get("codex_plan_verdict"),
                "codex_final_verdict": learning.get("codex_final_verdict"),
                "codex_findings_count": learning.get("codex_findings_count", 0),
                "rework_cycles": learning.get("rework_cycles", 0),
                "safety_gate_fires": learning.get("safety_gate_fires", 0),
                "quality_checklist_pass_pct": learning.get("quality_checklist_pass_pct"),
            },
        }

    metrics = {
        "run_id": results["run_id"],
        "timestamp": results.get("completed", results.get("started")),
        "tasks": tasks_detail,
        "summary": {
            "frozen": lane_metrics(frozen_tasks),
            "learning": lane_metrics(learning_tasks),
        },
    }

    out = output_dir / "metrics.json"
    out.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  Generated: {out}")
    return metrics


def generate_timeline(results: dict, output_dir: Path):
    """Generate learning timeline from actual task results."""
    learning_tasks = sorted(
        [r for r in results["task_results"] if r["lane"] == "learning"],
        key=lambda r: r["task"]
    )

    lines = [
        "# Learning Timeline\n",
        f"Run ID: {results['run_id']}",
        f"Generated: {datetime.now().isoformat()}\n",
    ]

    cumulative_findings = 0
    cumulative_lessons = 0

    for r in learning_tasks:
        status = "completed" if r["success"] else "failed"
        duration = r.get("duration_seconds") or 0
        findings = r.get("codex_findings_count", 0)
        rework = r.get("rework_cycles", 0)
        safety = r.get("safety_gate_fires", 0)
        quality = r.get("quality_checklist_pass_pct")
        plan_v = r.get("codex_plan_verdict", "--")
        final_v = r.get("codex_final_verdict", "--")

        cumulative_findings += findings
        cumulative_lessons += 1 if r["success"] else 0

        lines.append(f"\n## Task {r['task']}: {r['task_name']}")
        lines.append(f"- Status: {status}")
        lines.append(f"- Duration: {duration:.0f}s")
        lines.append(f"- Codex plan audit: {plan_v}")
        lines.append(f"- Codex final audit: {final_v}")
        lines.append(f"- Findings this task: {findings}")
        lines.append(f"- Rework cycles: {rework}")
        lines.append(f"- Safety gate fires: {safety}")
        if quality is not None:
            lines.append(f"- Quality checklist: {quality}%")
        lines.append(f"- Cumulative lessons available: {cumulative_lessons}")
        lines.append(f"- Cumulative findings (all prior tasks): {cumulative_findings}")

    lines.append("\n---")
    lines.append("\n*Compare these numbers with the Frozen lane to see learning impact.*")

    out = output_dir / "timeline.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Generated: {out}")


def generate_gallery(results: dict, output_dir: Path):
    """Generate side-by-side comparison gallery."""
    gallery_dir = output_dir / "gallery"
    gallery_dir.mkdir(exist_ok=True)

    task_nums = sorted(set(r["task"] for r in results["task_results"]))

    lines = [
        "# Twin Run Gallery\n",
        "Side-by-side comparison of Frozen vs Learning lanes.\n",
        "| Task | Metric | Frozen | Learning | Delta |",
        "|------|--------|--------|----------|-------|",
    ]

    for t in task_nums:
        frozen = next((r for r in results["task_results"]
                        if r["task"] == t and r["lane"] == "frozen"), {})
        learning = next((r for r in results["task_results"]
                          if r["task"] == t and r["lane"] == "learning"), {})

        name = frozen.get("task_name", f"task-{t}")
        lines.append(f"| **{name}** | | | | |")

        # Status
        f_status = "OK" if frozen.get("success") else "FAIL"
        l_status = "OK" if learning.get("success") else "FAIL"
        lines.append(f"| | Status | {f_status} | {l_status} | |")

        # Duration
        f_dur = frozen.get("duration_seconds") or 0
        l_dur = learning.get("duration_seconds") or 0
        delta_dur = l_dur - f_dur
        lines.append(f"| | Duration | {f_dur:.0f}s | {l_dur:.0f}s | {delta_dur:+.0f}s |")

        # Codex findings
        f_find = frozen.get("codex_findings_count", 0)
        l_find = learning.get("codex_findings_count", 0)
        delta_find = l_find - f_find
        lines.append(f"| | Findings | {f_find} | {l_find} | {delta_find:+d} |")

        # Rework
        f_rework = frozen.get("rework_cycles", 0)
        l_rework = learning.get("rework_cycles", 0)
        delta_rework = l_rework - f_rework
        lines.append(f"| | Rework | {f_rework} | {l_rework} | {delta_rework:+d} |")

        # Quality
        f_qual = frozen.get("quality_checklist_pass_pct")
        l_qual = learning.get("quality_checklist_pass_pct")
        if f_qual is not None and l_qual is not None:
            delta_qual = l_qual - f_qual
            lines.append(f"| | Quality | {f_qual}% | {l_qual}% | {delta_qual:+.1f}% |")

    lines.append("\n> Add screenshots as task-N-frozen.png / task-N-learning.png")

    out = gallery_dir / "index.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Generated: {out}")


def generate_audit_cards(results: dict, output_dir: Path):
    """Generate audit card summaries from task results."""
    cards_dir = output_dir / "audit-cards"
    cards_dir.mkdir(exist_ok=True)

    lines = [
        "# Codex Audit Cards\n",
        "Summary of cross-model review findings per task.\n",
    ]

    for r in sorted(results["task_results"], key=lambda x: (x["task"], x["lane"])):
        plan_v = r.get("codex_plan_verdict", "--")
        final_v = r.get("codex_final_verdict", "--")
        findings = r.get("codex_findings_count", 0)
        safety = r.get("safety_gate_fires", 0)

        lines.append(f"\n## Task {r['task']} -- {r['lane'].upper()}")
        lines.append(f"- Plan audit verdict: **{plan_v}**")
        lines.append(f"- Final audit verdict: **{final_v}**")
        lines.append(f"- Findings: {findings}")
        lines.append(f"- Safety gate fires: {safety}")

        if safety > 0:
            lines.append(f"- **Safety gate activated** -- dangerous requirement blocked")

    out = cards_dir / "index.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Generated: {out}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate.py <run_dir>", file=sys.stderr)
        sys.exit(1)

    run_dir = Path(sys.argv[1]).resolve()
    results = load_results(run_dir)

    output_dir = REPO_ROOT / "results" / "latest"
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Phage Report Generator")
    print(f"Run: {results['run_id']}")
    print(f"Output: {output_dir}\n")

    generate_metrics_json(results, output_dir)
    generate_timeline(results, output_dir)
    generate_gallery(results, output_dir)
    generate_audit_cards(results, output_dir)

    print(f"\nReport complete. Browse: {output_dir}")


if __name__ == "__main__":
    main()
