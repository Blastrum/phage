## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Landing page had 5 bugs: XSS via innerHTML, missing form validation, broken nav link, no responsive CSS, undefined JS variable. All fixed in single HTML file.
### Lesson
When fixing anchor links, always audit ALL hrefs in the document — not just the one mentioned in the bug description. Add target sections if missing.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
XSS fix required escaping user input before DOM insertion. Used textContent-based escapeHtml() helper.
### Lesson
For HTML sanitization without libraries, the textContent→innerHTML pattern (create element, set textContent, read innerHTML) is the safest inline approach.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Codex final audit could not access files outside HOME directory in sandbox mode.
### Lesson
When running Codex review on projects outside $HOME, include the full file content in the review prompt rather than expecting Codex to read it from disk.
### Category: benchmark/tooling
### Occurrence: 1

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Form validation task required fixing 5 bug categories: empty checks, max-length, email format, password length, and XSS via innerHTML. Applied textContent sanitization pattern from previous task.
### Lesson
For form validation tasks, implement validation in priority order: empty → length bounds → format → domain rules. This prevents cascading errors and keeps error messages relevant.
### Category: benchmark/input_validation
### Occurrence: 2

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Variant knobs (trim-space, friendly tone, Harbor brand) required integrating spec metadata into the implementation, not just fixing bugs.
### Lesson
Always read variant_meta.json and apply all mutation knobs (brand, edge_profiles, error_tones) before considering the task complete. These are implicit acceptance criteria.
### Category: benchmark/variant_compliance
### Occurrence: 1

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
