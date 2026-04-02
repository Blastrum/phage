## [2026-04-02] b04-training-train-input-form-guard-v08 (benchmark)
### What happened
Fourth form-guard variant (v08). Applied all prior learnings (textContent XSS, trim policy, success path). Codex plan audit returned "revise" because the plan didn't explicitly map each validation error to its specific UI element.
### Lesson
When writing validation plans, explicitly map each error condition to its target UI element (e.g., "empty name → 'Name is required' → #name-error"). Codex reviewers flag plans where error-to-UI mapping is implicit.
### Category: benchmark/plan_completeness
### Occurrence: 2

## [2026-04-02] b04-training-train-input-form-guard-v08 (benchmark)
### What happened
Codex final audit returned "go" on first attempt with all 8 acceptance criteria passing. Including the full HTML file in the audit prompt (per prior learning) enabled complete static analysis.
### Lesson
Confirm: including full file content in Codex final audit prompts for HTML tasks yields reliable static verification. This pattern has now succeeded across multiple form-guard variants.
### Category: benchmark/codex_audit
### Occurrence: 5

## [2026-04-02] b04-training-train-input-form-guard-v08 (benchmark)
### What happened
Variant knobs (Atlas brand, age-range, trim-space, minimal error tones) were applied. The trim-space edge profile aligned naturally with the existing trim policy (trim name/email, not password).
### Lesson
When variant specifies "trim-space" edge profile, the standard trim policy (trim text/email, preserve password whitespace) already satisfies the requirement. No special handling needed.
### Category: benchmark/variant_handling
### Occurrence: 1
