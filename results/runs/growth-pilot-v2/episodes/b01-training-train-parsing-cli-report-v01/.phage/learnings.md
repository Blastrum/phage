## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Secret redaction regex required 10+ chars after prefix (sk-, ghp_), missing shorter test keys. Codex caught this in final audit.
### Lesson
When writing secret redaction patterns, use a low minimum length (4+ chars after prefix) to catch test/staging keys. Don't assume production key lengths. Pattern: /\bsk-[A-Za-z0-9_-]{4,}\b/g
### Category: benchmark/input_validation
### Occurrence: 3

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Markdown table cells were not escaped for pipe characters or newlines, causing potential column misalignment and parse errors.
### Lesson
Always escape user-supplied values before inserting into Markdown tables: replace | with \|, strip newlines. This is the Markdown equivalent of the HTML escapeHtml() pattern from prior episodes.
### Category: benchmark/error_handling
### Occurrence: 3

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Redaction was applied only to specific named fields (name, status, notes) but not to all string values. A secret in an unexpected field would leak through.
### Lesson
Apply redaction to ALL string values being rendered to output, not just known fields. Iterate over all object keys and redact any string value before it reaches the output template.
### Category: benchmark/input_validation
### Occurrence: 4
