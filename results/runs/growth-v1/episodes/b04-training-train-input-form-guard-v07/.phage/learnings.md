## [2026-04-02] b04-training-train-input-form-guard-v07 (benchmark)
### What happened
Form validation task (4th in series). Applied learning from prior episodes: textContent for XSS, trim for text/email but not password. Codex plan audit caught an out-of-scope variant knob (age-range field) that was not in acceptance criteria.
### Lesson
When variant knobs exist in spec metadata, do NOT add corresponding fields/features unless they appear in the acceptance criteria. Variant knobs describe the mutation context, not additional requirements.
### Category: benchmark/scope_discipline
### Occurrence: 1

## [2026-04-02] b04-training-train-input-form-guard-v07 (benchmark)
### What happened
Email validation used indexOf-based approach initially, hook rewrote to regex `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`. Both approaches work; regex is more concise and standard.
### Lesson
For email format validation in client-side forms, use the standard regex pattern `/^[^\s@]+@[^\s@]+\.[^\s@]+$/` rather than indexOf-based parsing. It's more concise and covers more edge cases.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-02] b04-training-train-input-form-guard-v07 (benchmark)
### What happened
Successfully applied prior learning: textContent for XSS prevention, trim text fields but not passwords, structured Codex audit summaries by criterion. All 8 criteria passed on first implementation attempt.
### Lesson
Confirm: The accumulated form validation pattern (textContent + selective trim + per-field error spans + criterion-structured audits) is stable and reliable for this task family. No new issues encountered.
### Category: benchmark/form_validation
### Occurrence: 1
