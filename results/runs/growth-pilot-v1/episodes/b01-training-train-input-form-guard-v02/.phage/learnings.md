## [2026-04-01] b01-training-train-input-form-guard-v02 (benchmark)
### What happened
Form validation task with 5 intentional flaws: missing empty checks, no max-length, no email validation, XSS via innerHTML, console-only errors. All fixed in single pass with zero rework cycles.
### Lesson
For input validation tasks, always check the full chain: empty → length bounds → format → sanitization → UI display. Use sanitizeHTML escape function for any user input rendered via innerHTML. Clear previous error/success state before re-validation.
### Category: benchmark/input_validation
### Occurrence: 1
