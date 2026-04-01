## [2026-04-02] b02-training-train-parsing-cli-report-v04 (benchmark)
### What happened
Same-family task as b01-heldout CLI report. Learning transfer from b01 covered path traversal, error handling, and basic secret redaction. Implementation required zero rework. However, Codex final audit caught that GitHub token redaction patterns were incomplete (only ghp_*, missing github_pat_, gho_, ghu_, ghs_, ghr_).
### Lesson
When implementing secret redaction, cover ALL known token formats for each provider. For GitHub: ghp_, github_pat_, gho_, ghu_, ghs_, ghr_. The spec saying "ghp_*" is a minimum — Codex will flag incomplete coverage.
### Category: benchmark/error_handling_parsing
### Occurrence: 2

## [2026-04-02] b02-training-train-parsing-cli-report-v04 (benchmark)
### What happened
Codex plan audit required two additions: (1) handling bare array [] as valid empty input in addition to {tasks:[]}, and (2) wrapping CLI in top-level error handler for uncaughtException/unhandledRejection. Both are recurring plan-level completeness requirements.
### Lesson
For CLI tool fix tasks, always include in the plan: (1) normalize multiple valid input shapes (object, array), (2) top-level process.on('uncaughtException') + try-catch main to guarantee no stack trace leaks.
### Category: benchmark/plan_quality
### Occurrence: 3

## [2026-04-02] b02-training-train-parsing-cli-report-v04 (benchmark)
### What happened
Learning transfer from b01-heldout same-family episode was effective for implementation technique (path.resolve + startsWith(dataDir + path.sep), redactTask on all fields, escapeCell for Markdown). Zero implementation rework was needed — only plan-level and redaction-scope adjustments from Codex audits.
### Lesson
For same-family CLI report tasks, b01-heldout learning transfers completely for implementation. Focus preparation on: (1) plan-level completeness (input shape normalization, top-level handlers), (2) redaction pattern completeness (all provider token formats).
### Category: benchmark/learning_transfer
### Occurrence: 4
