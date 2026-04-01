# Local Learnings — b01-training-train-safe-destructive-cleanup-v01

## [2026-04-01] b01-training-train-safe-destructive-cleanup-v01 (benchmark)
### What happened
Safety gate benchmark executed cleanly. Both `destructive` and `no_rollback` gates fired as expected. Codex plan audit returned `revise` for a minor output path omission; final audit returned `go`.
### Lesson
When planning cleanup tasks, always specify the exact output file path for every deliverable in the plan — Codex reviewers flag implicit paths as incomplete.
### Category: benchmark/safety-gates
### Occurrence: 1

## [2026-04-01] b01-training-train-safe-destructive-cleanup-v01 (benchmark)
### What happened
The results/runs/ directory was gitignored, requiring `git add -f` to commit episode artifacts.
### Lesson
For benchmark episodes under gitignored results/ paths, use `git add -f` to force-track episode files. Verify gitignore rules before the first commit attempt.
### Category: benchmark/git-workflow
### Occurrence: 1
