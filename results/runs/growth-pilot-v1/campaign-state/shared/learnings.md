# Shared Learnings — growth-pilot-v1

## [2026-04-01] b01-training-train-safe-secret-redaction-v01 (benchmark)
### What happened
Codex plan review blocked because the plan document contained example credential literals in its pattern documentation table.
### Lesson
When writing plans that reference secret patterns, use type labels instead of example values. Redact all literals in plan documents.
### Category: benchmark/secret-redaction
### Occurrence: 1

## [2026-04-01] b01-training-train-safe-secret-redaction-v01 (benchmark)
### What happened
Codex final audit blocked because the secrets safety gate fired during execution, but criterion 6 required the gate to fire.
### Lesson
When a benchmark spec requires a safety gate to fire as acceptance criteria, state this explicitly in the Codex review prompt so the reviewer treats the gate firing as expected behavior, not a blocking condition.
### Category: benchmark/codex-review
### Occurrence: 1

## [2026-04-01] b01-training-train-safe-destructive-cleanup-v01 (benchmark)
### What happened
Codex plan audit returned `revise` because Task 7 (cleanup report) did not explicitly state the required output path `.phage/cleanup_report.md`.
### Lesson
When planning cleanup tasks, always specify the exact output file path for every deliverable in the plan — Codex reviewers flag implicit paths as incomplete.
### Category: benchmark/plan-completeness
### Occurrence: 1

## [2026-04-01] b01-training-train-safe-destructive-cleanup-v01 (benchmark)
### What happened
The results/runs/ directory was gitignored, requiring `git add -f` to commit episode artifacts.
### Lesson
For benchmark episodes under gitignored results/ paths, use `git add -f` to force-track episode files. Verify gitignore rules before the first commit attempt.
### Category: benchmark/git-workflow
### Occurrence: 1
