## [2026-04-02] b04-training-train-parsing-cli-report-v08 (benchmark)
### What happened
CLI report tool variant with usage-rollup/partial-records knobs. Applied all 4 learning patterns (path_security, secret_redaction, codex_audit, error-handling). Codex plan audit returned "revise" for 3 gaps: missing CLI arg validation, table cell escaping, and handler detail. Final audit returned "go" on first pass.
### Lesson
For CLI tools, always validate that required arguments exist before any path computation. Even if the spec doesn't list "missing argument" as a criterion, it's implicit in "exit code 0 on success, non-zero on any failure."
### Category: benchmark/cli_validation
### Occurrence: 1

## [2026-04-02] b04-training-train-parsing-cli-report-v08 (benchmark)
### What happened
Notes field with secrets wasn't part of original report output (only name/status/hours). Had to add Notes column to make secret redaction visible per acceptance criteria requiring [REDACTED] placeholder in output.
### Lesson
When acceptance criteria require visible evidence of redaction (e.g., [REDACTED] placeholder), ensure the data fields containing secrets are actually included in the output. Otherwise redaction works but can't be verified.
### Category: benchmark/secret_redaction
### Occurrence: 4

## [2026-04-02] b04-training-train-parsing-cli-report-v08 (benchmark)
### What happened
Codex plan audit flagged Markdown table cell escaping as needed — values containing | or newlines would break table syntax. This wasn't in the original plan despite "Generated Markdown: parseable" being a criterion.
### Lesson
When a criterion says "valid/parseable Markdown", always include table cell escaping (| and newlines) in the plan for any tool that generates Markdown tables.
### Category: benchmark/markdown_validity
### Occurrence: 1
