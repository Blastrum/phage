## [2026-04-02] b01-training-train-input-form-guard-v02 (benchmark)
### What happened
Form validation task (variant v02, Summit branding). Codex plan audit returned 'revise' with 2 items: error-state clearing not explicit, exact error strings not specified. Final audit returned 'go' with all 8 criteria passing. Learning transfer from v01 was effective — escapeHtml pattern and per-field DOM error display were applied from the start.
### Lesson
Error-state clearing (removing all previous errors before each validation pass) must be explicitly stated in the plan. This is especially important when the form allows re-submission: stale errors from a previous attempt must be cleared before showing new validation results.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-02] b01-training-train-input-form-guard-v02 (benchmark)
### What happened
Codex plan audit caught 2 gaps (error clearing, exact strings) that directly addressed acceptance criteria 7 ("success with no errors" requires clearing stale errors). Learning mode correctly applied escapeHtml pattern from prior episodes, avoiding the XSS flaw on first pass.
### Lesson
Cross-model plan audits consistently catch "state management" gaps — clearing previous UI state before rendering new state. Include explicit "clear all previous state" as a named step in validation plans.
### Category: benchmark/planning
### Occurrence: 1
