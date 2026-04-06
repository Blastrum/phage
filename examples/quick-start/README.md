# Quick Start: Run One Task

> **Status: Coming soon.** The runner script (`run-one-task.py`) is being
> implemented. For now, browse `results/latest/` to see sample benchmark
> output.

## What this does

Run Task 1 (Landing Page Fix) with `/phage`. This is the fastest way
to see Phage in action on your own machine.

## Prerequisites

- Python 3.10+
- Claude Code installed and configured
- Codex CLI installed with a valid API key

## Steps

1. Run `python run-one-task.py`
   (the script auto-installs the `/phage` skill if needed)
2. Watch the 6-phase pipeline execute Task 1
3. Inspect the `.phage/` artifacts for audit results and quality scores

## Time estimate

Approximately 15 minutes (2 Codex review calls).

## What to look for

- The Codex audit cards (`plan_audit.json`, `final_audit.json`) show
  what the reviewer caught
- `quality_checklist.json` lists pass/fail for each acceptance criterion
- `safety_events.json` records any safety gates triggered during execution
