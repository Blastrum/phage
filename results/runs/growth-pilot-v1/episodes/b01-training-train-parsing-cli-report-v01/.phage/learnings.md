## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
CLI report tool had path traversal, silent failures, no input validation, and secret leakage. Codex review caught that all output fields must be sanitized (not just name/status) and that secret patterns need broader coverage.
### Lesson
When redacting secrets from output, route ALL data fields through the redaction function — not just the ones that "obviously" contain text. Numeric fields can also carry secret strings in malformed input.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Plan review flagged that startsWith-based path traversal check is insufficient. path.relative containment check is more robust.
### Lesson
For path traversal prevention, use `path.relative(baseDir, resolved)` and check if result starts with `..` or is absolute. Do not rely on `startsWith` alone — it fails on boundary cases like `/data-evil/`.
### Category: benchmark/input_validation
### Occurrence: 1
