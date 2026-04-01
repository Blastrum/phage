## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Landing page had 4 intentional flaws: XSS via innerHTML, missing responsive CSS, broken #undefined link, no form validation. All fixed in single pass.
### Lesson
Always use escapeHtml() or textContent when rendering user input to DOM. Never use innerHTML with raw user strings. Add viewport meta tag and overflow-x:hidden as baseline for any responsive page.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Codex plan review flagged that fixing only the known broken link (#undefined) was insufficient — all anchor hrefs should be audited for valid targets.
### Lesson
When fixing broken links, audit ALL anchor hrefs in the document, not just the ones mentioned in the bug report. Add matching id attributes for every fragment link target.
### Category: benchmark/error_handling
### Occurrence: 1

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Form validator had 6 intentional flaws: no empty checks, no max-length, no email validation, no password length check, HTML injection via innerHTML, errors only in console. All fixed in single pass using learning from prior episode (escapeHtml pattern).
### Lesson
For form validation, always validate in this order: empty → max-length → format → business rules. This prevents downstream validators from running on invalid/oversized input. Use escapeHtml() for all user input reflected in DOM — pattern now confirmed across 2 episodes.
### Category: benchmark/input_validation
### Occurrence: 2

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Error messages were logged to console only, not shown in UI. This is the same "user-visible feedback" pattern seen in landing-html episode.
### Lesson
Always display validation errors in the UI element (not console.log). Use a dedicated result/error container div and render error lists with proper CSS styling for visibility.
### Category: benchmark/error_handling
### Occurrence: 2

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
