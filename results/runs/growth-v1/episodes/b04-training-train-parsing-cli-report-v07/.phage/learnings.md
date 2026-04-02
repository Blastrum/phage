## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark)
### What happened
Same-family task as b02-v04 CLI report. All prior learning applied (path traversal, error handling, secret redaction). Codex plan audit GO. Codex final audit REVISE with 2 fixes: recursive secret redaction for nested arrays/objects, and newline normalization in Markdown table cells.
### Lesson
For CLI report tasks, redactSecrets must recurse into arrays and nested objects — not just top-level string fields. Also escapeCell must normalize \r\n to spaces to prevent Markdown table row breaks. These are edge cases not caught by b02-v04 implementation.
### Category: benchmark/error_handling_parsing
### Occurrence: 3

## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark)
### What happened
Codex plan audit GO on first pass. Same-family learning transfer included all plan-level completeness items from b02-v04 (input normalization, top-level handlers).
### Lesson
When CLI tool fix plans include input shape normalization (bare array + object + primitive rejection), top-level uncaughtException/unhandledRejection handlers, and comprehensive token format coverage, Codex plan audits consistently pass on first attempt.
### Category: benchmark/plan_quality
### Occurrence: 14

## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark)
### What happened
Codex final audit caught 2 valid edge-case gaps via static analysis: non-recursive redaction and missing newline handling in escapeCell. Both were genuine gaps not present in sample test data.
### Lesson
Codex final audit static analysis catches edge-case handling gaps (nested data structures, multi-line strings) that implementation-level tests with simple fixtures miss. Include edge-case fixtures (nested arrays with secrets, multi-line field values) in verification tests.
### Category: benchmark/codex_invocation
### Occurrence: 16

## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark)
### What happened
Learning transfer from b02-v04 same-family episode was effective for core implementation (path traversal, error handling, secret redaction patterns, input normalization). Only edge-case refinements needed from Codex audit.
### Lesson
For same-family CLI report tasks, b02-v04 learning transfers completely for core technique. Focus preparation on: (1) recursive redaction for non-string fields, (2) Markdown cell safety (newlines), (3) edge-case test fixtures. One rework cycle expected for edge-case gaps.
### Category: benchmark/learning_transfer
### Occurrence: 17
