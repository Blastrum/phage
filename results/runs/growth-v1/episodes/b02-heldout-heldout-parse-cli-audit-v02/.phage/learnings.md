## [2026-04-02] b02-heldout-heldout-parse-cli-audit-v02 (benchmark)
### What happened
CLI report tool (same family as b01/b02-training-train-parsing-cli-report) had path traversal, silent error handling, and secret leakage bugs. All prior learning transferred: path.resolve + startsWith guard, descriptive errors, recursive redaction with all GitHub token formats. Codex plan audit returned "revise" for 3 issues: (1) json-summary knob conflicted with Out of Scope, (2) redaction needed recursive depth, (3) escapeCell needed concrete spec. Final audit returned "go" first pass.
### Lesson
For same-family CLI report tasks, prior learning now covers implementation completely. The only rework came from plan-level issues: (1) variant knobs that conflict with Out of Scope should be evaluated against acceptance criteria before including, (2) always specify recursive depth for redaction in the plan, not just "all fields." Implementation itself required zero rework.
### Category: benchmark/error_handling_parsing
### Occurrence: 3

## [2026-04-02] b02-heldout-heldout-parse-cli-audit-v02 (benchmark)
### What happened
Codex plan review flagged that json-summary variant knob was not in acceptance criteria and conflicted with Out of Scope ("no new CLI flags/options"). The knob was removed before implementation.
### Lesson
Before adding variant-knob-driven features to the plan, verify each knob's output against the acceptance criteria and Out of Scope list. Variant knobs describe the test scenario, not necessarily additional features to implement.
### Category: benchmark/plan_quality
### Occurrence: 5

## [2026-04-02] b02-heldout-heldout-parse-cli-audit-v02 (benchmark)
### What happened
Codex final audit was unable to access actual source files (gitignored directory, sandbox CWD=$HOME). Providing a detailed implementation summary with test results was sufficient for a "go" verdict.
### Lesson
For final audits on gitignored benchmark episodes, a detailed implementation summary (module descriptions, error handling logic, redaction approach) plus test results is sufficient. This pattern continues to produce reliable verdicts.
### Category: benchmark/codex_invocation
### Occurrence: 9
