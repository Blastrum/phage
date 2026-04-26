#!/usr/bin/env python3
"""
Phage Research Quick Start: Run One Benchmark Task

Runs Task 1 (Landing Page Fix) through the internal benchmark flow.
This is the fastest way to inspect legacy benchmark artifacts.

Prerequisites:
  - Claude Code CLI installed
  - Codex CLI installed with API key

Usage:
  python run-one-task.py
"""

import sys
from pathlib import Path

# Add benchmark directory to path so we can import run.py
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "benchmark"))

from run import setup_run_directory, run_task  # noqa: E402
from datetime import datetime


def main():
    print("Phage Research Quick Start")
    print("=" * 40)
    print("Running Task 1 (Landing Page Fix) through internal benchmark flow.\n")

    # Check adapter file is installed
    commands_dir = Path.home() / ".claude" / "commands"
    skill = commands_dir / "phage-learning.md"

    if not skill.exists():
        print("Skill not found. Installing /phage-learning...")
        adapter_src = REPO_ROOT / "adapters" / "claude-code" / "phage-learning.md"

        commands_dir.mkdir(parents=True, exist_ok=True)

        import shutil
        shutil.copy2(adapter_src, skill)
        print(f"  Copied phage-learning.md to {commands_dir}")

    # Create run directory
    run_id = f"quickstart-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    run_dir = setup_run_directory(run_id)

    print(f"\nRun ID: {run_id}")
    print(f"Results: {run_dir}")
    print(f"\nThis will use the internal benchmark flow and may make Codex review calls.\n")

    # Run Task 1 with the learning-enabled internal benchmark command
    result = run_task(1, "learning", run_dir, timeout_min=30)

    # Summary
    print(f"\n{'='*40}")
    print(f"QUICK START COMPLETE")
    print(f"{'='*40}")
    print(f"Result: {'OK' if result['success'] else 'FAILED'}"
          f"  ({result['duration_seconds']:.0f}s)")
    print(f"\nResults: {run_dir}")
    print(f"Artifacts: {run_dir}/learning/task-1/.phage/")
    print(f"\nCheck plan_audit.json and final_audit.json for reviewer findings.")


if __name__ == "__main__":
    main()
