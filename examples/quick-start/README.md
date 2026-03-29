# Quick Start: Run One Task

> **Status: Coming soon.** The runner script (`run-one-task.py`) is being
> implemented. For now, browse `results/latest/` to see sample benchmark
> output.

## What this will do (once available)

Run Task 1 (Landing Page Fix) on both Frozen and Learning lanes.
This is the fastest way to see TwoPass in action on your own machine.

## Prerequisites (for when the runner is ready)

- Python 3.10+
- Claude Code installed and configured
- Codex CLI installed with a valid API key

## Planned steps

1. Copy adapter skills to Claude Code
2. Run `python run-one-task.py`
3. Compare Frozen vs Learning output side by side

## Time estimate

Approximately 30 minutes (4 Codex review calls).

## What to look for

- Both lanes solve the same task
- The Codex audit cards show what the reviewer caught
- In a single-task run, Frozen and Learning produce similar results
  (learning differences emerge across multiple tasks)
