## [2026-04-02] b01-training-train-input-form-guard-v02 (benchmark)
### What happened
Form validation task with 6 known flaws (empty checks, max-length, email format, password length, XSS via innerHTML, console-only errors). All fixed in single pass with escapeHtml() + per-field DOM error divs + validation chain.
### Lesson
For form validation tasks, always check: empty fields, max-length boundaries, format validation, minimum length constraints, XSS via innerHTML (use textContent or escape), and ensure errors are rendered in DOM not just console. Apply maxlength HTML attribute as defense-in-depth alongside JS validation.
### Category: benchmark/input_validation
### Occurrence: 1
