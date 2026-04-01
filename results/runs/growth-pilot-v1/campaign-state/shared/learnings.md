## [2026-04-01] b01-training-train-input-form-guard-v02 (benchmark)
### What happened
Form validation task with 5 intentional flaws: missing empty checks, no max-length, no email validation, XSS via innerHTML, console-only errors. All fixed in single pass with zero rework cycles.
### Lesson
For input validation tasks, always check the full chain: empty → length bounds → format → sanitization → UI display. Use sanitizeHTML escape function for any user input rendered via innerHTML. Clear previous error/success state before re-validation.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v02 (benchmark)
### What happened
CLI report tool with 4 intentional flaws: path traversal via unsanitized path.join, silent catch blocks, no data validation, secrets passed through to output. All fixed in single pass. Codex plan audit caught path traversal containment check needing `baseDir + path.sep` pattern.
### Lesson
For path traversal prevention, always use canonical containment: `path.resolve()` + `startsWith(baseDir + path.sep)` — plain `startsWith(baseDir)` allows sibling-prefix bypass. For secret redaction, reset `lastIndex` on global regexes before each use. When Codex flags string escaping issues, verify in the actual runtime (file execution) rather than bash one-liners.
### Category: benchmark/error_handling_parsing
### Occurrence: 1
