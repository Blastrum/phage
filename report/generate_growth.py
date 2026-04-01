#!/usr/bin/env python3
"""
Generate canonical growth benchmark artifacts from a campaign run directory.

Usage:
  python generate_growth.py <run_dir>
"""

import csv
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_PATH = REPO_ROOT / "results" / "evidence" / "100-run-growth.json"


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)


def _read_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def _read_jsonl_latest(path: Path) -> dict[str, dict]:
    latest: dict[str, dict] = {}
    if not path.exists():
        return latest

    for index, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        payload = json.loads(line)
        payload["_line_number"] = index
        latest[payload["episode_id"]] = payload
    return latest


def _count_headings(path: Path, prefix: str) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.startswith(prefix))


def _count_pattern_promotions(path: Path) -> int:
    if not path.exists():
        return 0

    count = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.lower().startswith("- occurrences:"):
            try:
                value = int(line.split(":", 1)[1].strip())
            except ValueError:
                continue
            if value >= 5:
                count += 1
    return count


def _avg(values: list[float | int]) -> float | None:
    if not values:
        return None
    return round(sum(values) / len(values), 1)


def _pct_delta(first: float | None, last: float | None) -> float | None:
    if first is None or last is None or first == 0:
        return None
    return round(((last - first) / first) * 100, 1)


def _load_checkpoint_rows(run_dir: Path) -> list[dict]:
    rows = []
    checkpoints_dir = run_dir / "checkpoints"
    if not checkpoints_dir.exists():
        return rows

    for checkpoint_file in sorted(checkpoints_dir.glob("checkpoint-*.json")):
        payload = _read_json(checkpoint_file, {})
        if payload:
            rows.append(payload)
    return rows


def compute_checkpoint_scores(campaign: dict, latest_records: dict[str, dict]) -> list[dict]:
    rows = []
    for block in campaign.get("blocks", []):
        heldout_ids = [episode["episode_id"] for episode in block.get("heldout_episodes", [])]
        block_records = [
            latest_records[episode_id]
            for episode_id in heldout_ids
            if episode_id in latest_records and latest_records[episode_id].get("status") == "completed"
        ]
        if not block_records:
            continue

        completed_cumulative = sum(
            1
            for record in latest_records.values()
            if record.get("status") == "completed" and record.get("block", 0) <= block["block"]
        )
        go_count = sum(1 for record in block_records if record.get("codex_final_verdict") == "go")
        rows.append(
            {
                "checkpoint": block["block"],
                "episodes_completed": completed_cumulative,
                "heldout_final_go_rate": round((go_count / len(block_records)) * 100, 1),
                "heldout_avg_findings": _avg(
                    [record.get("codex_findings_count", 0) for record in block_records]
                ),
                "heldout_avg_rework": _avg(
                    [record.get("rework_cycles", 0) for record in block_records]
                ),
                "heldout_avg_duration_seconds": _avg(
                    [record.get("duration_seconds", 0) for record in block_records]
                ),
            }
        )
    return rows


def compute_growth_deltas(checkpoint_scores: list[dict]) -> dict:
    if len(checkpoint_scores) < 2:
        return {
            "heldout_final_go_rate_delta_points": None,
            "heldout_findings_delta_pct": None,
            "heldout_rework_delta_pct": None,
            "heldout_duration_delta_pct": None,
        }

    first = checkpoint_scores[0]
    last = checkpoint_scores[-1]
    return {
        "heldout_final_go_rate_delta_points": round(
            (last["heldout_final_go_rate"] or 0) - (first["heldout_final_go_rate"] or 0),
            1,
        ),
        "heldout_findings_delta_pct": _pct_delta(
            first.get("heldout_avg_findings"),
            last.get("heldout_avg_findings"),
        ),
        "heldout_rework_delta_pct": _pct_delta(
            first.get("heldout_avg_rework"),
            last.get("heldout_avg_rework"),
        ),
        "heldout_duration_delta_pct": _pct_delta(
            first.get("heldout_avg_duration_seconds"),
            last.get("heldout_avg_duration_seconds"),
        ),
    }


def compute_growth_monotonic(checkpoint_scores: list[dict]) -> bool:
    if len(checkpoint_scores) < 2:
        return False

    previous = checkpoint_scores[0]
    for current in checkpoint_scores[1:]:
        if current["heldout_final_go_rate"] < previous["heldout_final_go_rate"]:
            return False
        if current["heldout_avg_findings"] > previous["heldout_avg_findings"]:
            return False
        previous = current
    return True


def load_external_anchor(run_dir: Path) -> dict:
    anchor_dir = run_dir / "external-anchor"
    baseline = _read_json(anchor_dir / "baseline.json", {})
    final = _read_json(anchor_dir / "final.json", {})
    provider = baseline.get("provider") or final.get("provider") or "deferred"

    score_delta = None
    pass_count_delta = None
    if baseline.get("score") is not None and final.get("score") is not None:
        score_delta = round(final["score"] - baseline["score"], 1)
    if baseline.get("pass_count") is not None and final.get("pass_count") is not None:
        pass_count_delta = int(final["pass_count"] - baseline["pass_count"])

    status = final.get("status") or baseline.get("status") or "pending"

    return {
        "provider": provider,
        "baseline": {
            "tasks": baseline.get("tasks", 0),
            "score": baseline.get("score"),
            "pass_count": baseline.get("pass_count"),
        },
        "final": {
            "tasks": final.get("tasks", 0),
            "score": final.get("score"),
            "pass_count": final.get("pass_count"),
        },
        "delta": {
            "score_delta": score_delta,
            "pass_count_delta": pass_count_delta,
        },
        "status": status,
    }


def compute_learning_state_stats(run_dir: Path, latest_records: dict[str, dict]) -> dict:
    shared_dir = run_dir / "campaign-state" / "shared"
    learnings_path = shared_dir / "learnings.md"
    patterns_path = shared_dir / "learnings_patterns.md"
    return {
        "episode_lessons": _count_headings(learnings_path, "## ["),
        "compressed_patterns": _count_headings(patterns_path, "## Pattern:"),
        "promotion_candidates": _count_pattern_promotions(patterns_path),
        "lesson_reuse_events": sum(
            1
            for record in latest_records.values()
            if record.get("status") == "completed" and record.get("learning_state_present_before")
        ),
    }


def compute_summary(
    campaign: dict,
    state: dict,
    checkpoint_scores: list[dict],
    growth_deltas: dict,
    external_anchor: dict,
) -> dict:
    growth_positive = False
    if len(checkpoint_scores) >= 2:
        findings_delta = growth_deltas.get("heldout_findings_delta_pct")
        rework_delta = growth_deltas.get("heldout_rework_delta_pct")
        go_delta = growth_deltas.get("heldout_final_go_rate_delta_points")
        growth_positive = (
            (
                findings_delta is not None
                and findings_delta <= -30.0
                and rework_delta is not None
                and rework_delta <= -25.0
            )
            or (go_delta is not None and go_delta >= 25.0)
        )

    external_improved = any(
        value is not None and value > 0
        for value in [
            external_anchor["delta"].get("score_delta"),
            external_anchor["delta"].get("pass_count_delta"),
        ]
    )

    return {
        "operational_success": (
            state.get("campaign_status") == "completed"
            and len(state.get("completed_blocks", [])) == campaign.get("block_count", 0)
        ),
        "growth_positive": growth_positive,
        "growth_strong": growth_positive and external_improved,
        "growth_monotonic": compute_growth_monotonic(checkpoint_scores),
    }


def build_evidence(run_dir: Path) -> dict:
    campaign_path = run_dir / "campaign.json"
    state_path = run_dir / "state.json"
    episodes_path = run_dir / "episodes.jsonl"

    campaign = _read_json(campaign_path, {})
    state = _read_json(state_path, {})
    latest_records = _read_jsonl_latest(episodes_path)
    checkpoint_scores = compute_checkpoint_scores(campaign, latest_records)
    growth_deltas = compute_growth_deltas(checkpoint_scores)
    learning_state_stats = compute_learning_state_stats(run_dir, latest_records)
    external_anchor = load_external_anchor(run_dir)
    summary = compute_summary(campaign, state, checkpoint_scores, growth_deltas, external_anchor)

    evidence = {
        "schema_version": "1.0",
        "run_id": campaign.get("run_id"),
        "campaign_status": state.get("campaign_status", "partial"),
        "started_at": campaign.get("started_at"),
        "completed_at": state.get("completed_at"),
        "block_count": campaign.get("block_count"),
        "run_count": campaign.get("run_count"),
        "training_run_count": campaign.get("training_run_count"),
        "heldout_run_count": campaign.get("heldout_run_count"),
        "total_duration_seconds": round(
            sum(
                record.get("duration_seconds", 0)
                for record in latest_records.values()
                if record.get("status") == "completed"
            ),
            1,
        ),
        "provider_invocations": {
            "claude_runs": sum(1 for record in latest_records.values() if record.get("status") == "completed"),
            "codex_audits": 2 * sum(
                1 for record in latest_records.values() if record.get("status") == "completed"
            ),
        },
        "summary": summary,
        "checkpoint_scores": checkpoint_scores,
        "growth_deltas": growth_deltas,
        "learning_state_stats": learning_state_stats,
        "external_anchor": external_anchor,
        "artifacts": {
            "campaign_json": _rel(campaign_path),
            "episodes_jsonl": _rel(episodes_path),
            "checkpoint_dir": _rel(run_dir / "checkpoints"),
            "external_anchor_dir": _rel(run_dir / "external-anchor"),
        },
        "limitations": state.get(
            "limitations",
            [
                "Generated variants are deterministic derivatives of benchmark families.",
                "External anchor remains optional until the BigCodeBench PoC passes.",
            ],
        ),
    }
    return evidence


def write_checkpoint_metrics_csv(checkpoint_scores: list[dict], output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "checkpoint",
                "episodes_completed",
                "heldout_final_go_rate",
                "heldout_avg_findings",
                "heldout_avg_rework",
                "heldout_avg_duration_seconds",
            ],
        )
        writer.writeheader()
        writer.writerows(checkpoint_scores)


def write_learning_state_stats_csv(
    checkpoint_rows: list[dict],
    current_stats: dict,
    output_path: Path,
):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "checkpoint",
                "episodes_completed",
                "episode_lessons",
                "compressed_patterns",
                "promotion_candidates",
                "lesson_reuse_events",
            ],
        )
        writer.writeheader()
        if checkpoint_rows:
            for row in checkpoint_rows:
                stats = row.get("learning_state_stats", current_stats)
                writer.writerow(
                    {
                        "checkpoint": row.get("checkpoint"),
                        "episodes_completed": row.get("episodes_completed"),
                        "episode_lessons": stats.get("episode_lessons"),
                        "compressed_patterns": stats.get("compressed_patterns"),
                        "promotion_candidates": stats.get("promotion_candidates"),
                        "lesson_reuse_events": stats.get("lesson_reuse_events"),
                    }
                )
        else:
            writer.writerow(
                {
                    "checkpoint": 0,
                    "episodes_completed": 0,
                    **current_stats,
                }
            )


def write_external_anchor_csv(external_anchor: dict, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["stage", "provider", "status", "tasks", "score", "pass_count"],
        )
        writer.writeheader()
        for stage in ["baseline", "final"]:
            payload = external_anchor.get(stage, {})
            writer.writerow(
                {
                    "stage": stage,
                    "provider": external_anchor.get("provider"),
                    "status": external_anchor.get("status"),
                    "tasks": payload.get("tasks"),
                    "score": payload.get("score"),
                    "pass_count": payload.get("pass_count"),
                }
            )


def generate_readme_summary(evidence: dict, output_path: Path):
    summary = evidence.get("summary", {})
    checkpoint_scores = evidence.get("checkpoint_scores", [])
    growth_deltas = evidence.get("growth_deltas", {})
    external_anchor = evidence.get("external_anchor", {})

    lines = ["### 100-Run Growth Benchmark Results", ""]

    if checkpoint_scores:
        lines.extend(
            [
                "| Checkpoint | Episodes | Held-out GO rate | Avg findings | Avg rework | Avg duration |",
                "|------------|----------|------------------|--------------|------------|--------------|",
            ]
        )
        for row in checkpoint_scores:
            lines.append(
                "| {checkpoint} | {episodes_completed} | {heldout_final_go_rate}% | "
                "{heldout_avg_findings} | {heldout_avg_rework} | {heldout_avg_duration_seconds}s |".format(
                    **row
                )
            )
        lines.append("")
    else:
        lines.append("_No completed checkpoints yet._")
        lines.append("")

    lines.append("**Growth deltas:**")
    delta_map = [
        ("Held-out findings", growth_deltas.get("heldout_findings_delta_pct"), "%"),
        ("Held-out rework", growth_deltas.get("heldout_rework_delta_pct"), "%"),
        ("Held-out GO rate", growth_deltas.get("heldout_final_go_rate_delta_points"), " points"),
        ("Held-out duration", growth_deltas.get("heldout_duration_delta_pct"), "%"),
    ]
    for label, value, suffix in delta_map:
        rendered = f"{value:+.1f}{suffix}" if value is not None else "Pending"
        lines.append(f"- {label}: **{rendered}**")
    lines.append("")

    anchor_status = external_anchor.get("status", "pending")
    if anchor_status == "completed":
        baseline = external_anchor["baseline"]
        final = external_anchor["final"]
        delta = external_anchor["delta"]
        if delta.get("score_delta") is not None:
            delta_text = f" ({delta['score_delta']:+.1f})"
            lines.append(
                "External anchor ({provider}): baseline {base} -> final {final}{delta}".format(
                    provider=external_anchor.get("provider", "external"),
                    base=baseline.get("score"),
                    final=final.get("score"),
                    delta=delta_text,
                )
            )
        else:
            lines.append(
                "External anchor ({provider}): baseline {base} -> final {final}".format(
                    provider=external_anchor.get("provider", "external"),
                    base=baseline.get("pass_count"),
                    final=final.get("pass_count"),
                )
            )
    elif anchor_status == "deferred":
        lines.append(f"External anchor ({external_anchor.get('provider', 'external')}): Deferred")
    else:
        lines.append(f"External anchor ({external_anchor.get('provider', 'external')}): Pending")
    lines.append("")

    if summary.get("growth_strong") and summary.get("growth_monotonic"):
        claim = "stable compounding growth"
    elif summary.get("growth_positive") and summary.get("growth_monotonic"):
        claim = "improving with a stable curve"
    elif summary.get("growth_positive") and not summary.get("growth_monotonic"):
        claim = "improving with variance"
    else:
        claim = "evidence of learning accumulation, but no strong growth claim yet"
    lines.append(f"Claim line: **{claim}**")

    output_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def regenerate_growth_outputs(run_dir: Path) -> dict:
    run_dir = run_dir.resolve()
    evidence = build_evidence(run_dir)

    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_PATH.write_text(
        json.dumps(evidence, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    checkpoint_rows = _load_checkpoint_rows(run_dir)
    data_dir = run_dir / "data"
    write_checkpoint_metrics_csv(evidence["checkpoint_scores"], data_dir / "checkpoint_metrics.csv")
    write_learning_state_stats_csv(
        checkpoint_rows,
        evidence["learning_state_stats"],
        data_dir / "learning_state_stats.csv",
    )
    write_external_anchor_csv(evidence["external_anchor"], data_dir / "external_anchor_scores.csv")
    generate_readme_summary(evidence, run_dir / "readme-summary.md")
    return evidence


def main():
    if len(sys.argv) != 2:
        print("Usage: python generate_growth.py <run_dir>", file=sys.stderr)
        sys.exit(1)

    run_dir = Path(sys.argv[1]).resolve()
    if not run_dir.exists():
        print(f"Run directory not found: {run_dir}", file=sys.stderr)
        sys.exit(1)

    evidence = regenerate_growth_outputs(run_dir)
    print(f"Generated growth evidence: {EVIDENCE_PATH}")
    print(f"Run summary: {run_dir / 'readme-summary.md'}")
    print(f"Status: {evidence['campaign_status']}")


if __name__ == "__main__":
    main()
