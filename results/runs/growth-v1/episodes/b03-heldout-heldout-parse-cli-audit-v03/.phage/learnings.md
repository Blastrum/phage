## [2026-04-02] b03-heldout-heldout-parse-cli-audit-v03 (benchmark)
### What happened
Secret redaction used whole-value prefix matching (^sk-). Codex final audit caught that embedded secrets in free-text fields (e.g., "Using API key sk-xxx for staging") passed through unredacted.
### Lesson
For secret redaction, use substring regex patterns (not anchored ^) so secrets embedded in longer strings are also caught. Use word-boundary anchors (\b) with minimum length to avoid false positives.
### Category: benchmark/secret_redaction
### Occurrence: 3

## [2026-04-02] b03-heldout-heldout-parse-cli-audit-v03 (benchmark)
### What happened
Markdown table cells received raw string values without escaping pipe (|), backslash, or newline characters. Valid JSON input could produce broken Markdown.
### Lesson
When generating Markdown tables from user data, always escape pipe characters (\|), backslashes (\\), and replace newlines with spaces in cell content.
### Category: benchmark/markdown_safety
### Occurrence: 1

## [2026-04-02] b03-heldout-heldout-parse-cli-audit-v03 (benchmark)
### What happened
Codex plan audit flagged that the plan only supported {tasks:[...]} object shape but the spec mentions "empty input array" which could be bare []. Adding support for both shapes was straightforward.
### Lesson
When spec mentions "empty input", consider all valid JSON shapes (bare array, object with array property) and normalize early. Plan should explicitly state supported input shapes.
### Category: benchmark/input_validation
### Occurrence: 5
