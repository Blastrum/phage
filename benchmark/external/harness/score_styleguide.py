#!/usr/bin/env python3
"""Score style guide benchmark results using pylint.

Reads results from styleguide_results/ and produces scores.json
with per-rule and aggregate accuracy metrics.

Usage:
  python score_styleguide.py                    # Score all results
  python score_styleguide.py --results-dir DIR  # Custom results directory
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def get_default_results_dir():
    return Path(__file__).parent.parent / "styleguide_results"


def get_corpus_dir():
    return Path(__file__).parent.parent / "styleguide_corpus"


def load_rules(corpus_dir: Path) -> dict:
    """Load rule definitions keyed by rule_id."""
    rules_file = corpus_dir / "rules.json"
    if not rules_file.exists():
        print(f"ERROR: {rules_file} not found")
        sys.exit(1)
    rules = json.loads(rules_file.read_text(encoding="utf-8"))
    return {r["rule_id"]: r for r in rules}


def score_file(fixed_file: Path, rule: dict, tmp_dir: Path) -> bool:
    """Run pylint on a fixed file and check for target rule violations."""
    if not fixed_file.exists():
        return False

    code = fixed_file.read_text(encoding="utf-8")
    if not code.strip():
        return False

    tmp_file = tmp_dir / "score_check.py"
    tmp_file.write_text(code, encoding="utf-8")

    try:
        result = subprocess.run(
            ["pylint", *rule["pylint_args"], "--score=no", str(tmp_file)],
            capture_output=True, text=True, timeout=30,
        )
        target_msgs = [
            line for line in result.stdout.strip().split("\n")
            if line.strip() and rule["rule_id"].lower() in line.lower()
        ]
        return len(target_msgs) == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def collect_results(results_dir: Path) -> dict:
    """Collect all per-task result.json files."""
    lanes = {}
    for lane in ["frozen", "learning"]:
        lane_dir = results_dir / lane
        if not lane_dir.exists():
            continue
        lanes[lane] = {}
        for task_dir in sorted(lane_dir.iterdir()):
            if not task_dir.is_dir():
                continue
            result_file = task_dir / "result.json"
            if result_file.exists():
                data = json.loads(result_file.read_text(encoding="utf-8"))
                lanes[lane][data["task_id"]] = data
    return lanes


def main():
    parser = argparse.ArgumentParser(description="Score style guide benchmark results")
    parser.add_argument("--results-dir", type=Path, default=None,
                        help="Results directory (default: styleguide_results/)")
    parser.add_argument("--rescore", action="store_true",
                        help="Re-score fixed files with pylint (ignore saved results)")
    args = parser.parse_args()

    results_dir = args.results_dir or get_default_results_dir()
    corpus_dir = get_corpus_dir()

    if not results_dir.exists():
        print(f"ERROR: {results_dir} not found. Run styleguide_run.py first.")
        sys.exit(1)

    rules = load_rules(corpus_dir)
    lanes = collect_results(results_dir)

    if not lanes:
        print("ERROR: No lane results found.")
        sys.exit(1)

    tmp_dir = Path(tempfile.mkdtemp(prefix="styleguide_rescore_"))

    # Compute per-rule scores
    scores = {"per_rule": {}, "aggregate": {}}

    for lane_name, lane_data in sorted(lanes.items()):
        total_pass = 0
        total_tasks = 0

        for task_id, task_data in sorted(lane_data.items()):
            rule_id = task_data["rule_id"]

            if rule_id not in scores["per_rule"]:
                scores["per_rule"][rule_id] = {
                    "symbol": rules[rule_id]["symbol"] if rule_id in rules else "unknown",
                    "taxonomy": rules[rule_id]["taxonomy"] if rule_id in rules else "unknown",
                    "total": 0,
                }

            # Use saved result or rescore
            if args.rescore and rule_id in rules:
                fixed_file = results_dir / lane_name / task_id / "fixed.py"
                passed = score_file(fixed_file, rules[rule_id], tmp_dir)
            else:
                passed = task_data.get("passed", False)

            key = f"{lane_name}_pass"
            scores["per_rule"][rule_id][key] = scores["per_rule"][rule_id].get(key, 0) + (1 if passed else 0)

            if lane_name == "frozen":
                scores["per_rule"][rule_id]["total"] = scores["per_rule"][rule_id].get("total", 0) + 1

            total_pass += 1 if passed else 0
            total_tasks += 1

        rate = round(total_pass / total_tasks * 100, 1) if total_tasks > 0 else 0.0
        scores["aggregate"][f"{lane_name}_pass"] = total_pass
        scores["aggregate"][f"{lane_name}_total"] = total_tasks
        scores["aggregate"][f"{lane_name}_rate"] = rate

    # Compute deltas
    if "frozen_rate" in scores["aggregate"] and "learning_rate" in scores["aggregate"]:
        scores["aggregate"]["delta_pp"] = round(
            scores["aggregate"]["learning_rate"] - scores["aggregate"]["frozen_rate"], 1
        )

    for rule_id, rule_scores in scores["per_rule"].items():
        frozen_pass = rule_scores.get("frozen_pass", 0)
        learning_pass = rule_scores.get("learning_pass", 0)
        total = rule_scores.get("total", 1)
        if total > 0:
            rule_scores["frozen_rate"] = round(frozen_pass / total * 100, 1)
            if "learning_pass" in rule_scores:
                rule_scores["learning_rate"] = round(learning_pass / total * 100, 1)
                rule_scores["delta_pp"] = round(rule_scores["learning_rate"] - rule_scores["frozen_rate"], 1)

    # Save scores
    scores_file = results_dir / "scores.json"
    scores_file.write_text(json.dumps(scores, indent=2), encoding="utf-8")

    # Print summary
    print("=" * 70)
    print(f"{'Rule':<8} {'Symbol':<28} {'Frozen':>8} {'Learning':>10} {'Delta':>8}")
    print("-" * 70)
    for rule_id in sorted(scores["per_rule"].keys()):
        rs = scores["per_rule"][rule_id]
        frozen = f"{rs.get('frozen_pass', 0)}/{rs['total']}"
        learning = f"{rs.get('learning_pass', '-')}/{rs['total']}" if "learning_pass" in rs else "N/A"
        delta = f"{rs.get('delta_pp', 0):+.0f}pp" if "delta_pp" in rs else "N/A"
        print(f"{rule_id:<8} {rs['symbol']:<28} {frozen:>8} {learning:>10} {delta:>8}")

    print("-" * 70)
    agg = scores["aggregate"]
    frozen_str = f"{agg.get('frozen_pass', 0)}/{agg.get('frozen_total', 0)} ({agg.get('frozen_rate', 0):.1f}%)"
    print(f"{'TOTAL':<8} {'':28} {frozen_str:>8}", end="")
    if "learning_rate" in agg:
        learning_str = f"{agg['learning_pass']}/{agg['learning_total']} ({agg['learning_rate']:.1f}%)"
        print(f" {learning_str:>10} {agg['delta_pp']:>+7.1f}pp")
    else:
        print()

    print(f"\nScores saved to: {scores_file}")


if __name__ == "__main__":
    main()
