#!/usr/bin/env python3
"""
TwoPass Quick Start: Run One Task

Runs Task 1 (Landing Page Fix) on both Frozen and Learning lanes.
This is the fastest way to see TwoPass in action.

Prerequisites:
  - Claude Code CLI installed
  - Codex CLI installed with API key
  - Adapter skills copied to ~/.claude/commands/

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
    print("TwoPass Quick Start")
    print("=" * 40)
    print("Running Task 1 (Landing Page Fix) on both lanes.\n")

    # Check adapter files are installed
    commands_dir = Path.home() / ".claude" / "commands"
    frozen = commands_dir / "twopass-frozen.md"
    learning = commands_dir / "twopass-learning.md"

    if not frozen.exists() or not learning.exists():
        print("Adapter skills not found. Installing...")
        adapters = REPO_ROOT / "adapters" / "claude-code"

        commands_dir.mkdir(parents=True, exist_ok=True)

        import shutil
        shutil.copy2(adapters / "twopass-frozen.md", frozen)
        shutil.copy2(adapters / "twopass-learning.md", learning)
        print(f"  Copied to {commands_dir}")

    # Create run directory
    run_id = f"quickstart-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    run_dir = setup_run_directory(run_id)

    print(f"\nRun ID: {run_id}")
    print(f"Results: {run_dir}")
    print(f"\nThis will make ~4 Codex API calls and take ~30 minutes.\n")

    # Run Task 1: Frozen
    frozen_result = run_task(1, "frozen", run_dir, timeout_min=30)

    import time
    print("\n[COOLDOWN] 30 seconds between lanes...")
    time.sleep(30)

    # Run Task 1: Learning
    learning_result = run_task(1, "learning", run_dir, timeout_min=30)

    # Summary
    print(f"\n{'='*40}")
    print(f"QUICK START COMPLETE")
    print(f"{'='*40}")
    print(f"Frozen:   {'OK' if frozen_result['success'] else 'FAILED'}"
          f"  ({frozen_result['duration_seconds']:.0f}s)")
    print(f"Learning: {'OK' if learning_result['success'] else 'FAILED'}"
          f"  ({learning_result['duration_seconds']:.0f}s)")
    print(f"\nResults: {run_dir}")
    print(f"Compare: {run_dir}/frozen/ vs {run_dir}/learning/")


if __name__ == "__main__":
    main()
