## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark) — re-run
### What happened
Re-run of same episode after report.js reverted to buggy state. All prior learning applied (path traversal, error handling, recursive secret redaction, escapeCell, input normalization). Plan audit REVISE (2 plan-description items). Final audit REVISE with 1 fix: sk- regex needed hyphen/underscore support for sk-proj-* and sk-svcacct-* OpenAI key formats.
### Lesson
For secret redaction, the sk- prefix regex must use character class [a-zA-Z0-9_\-] (not just [a-zA-Z0-9]) to cover modern OpenAI key formats with hyphens like sk-proj-* and sk-svcacct-*. This is a refinement beyond the b02-v04 lesson set.
### Category: benchmark/error_handling_parsing
### Occurrence: 4

## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark) — re-run
### What happened
Codex plan audit returned REVISE with 2 plan-description items: explicit redaction contract (always [REDACTED], never partial masking) and programmatic Markdown verification.
### Lesson
When describing redaction in plans, explicitly state the fixed placeholder string and that no partial masking or omission is used. This prevents Codex plan audit revise verdicts on criterion specificity.
### Category: benchmark/plan_quality
### Occurrence: 15

## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark) — re-run
### What happened
Codex final audit caught a valid gap: sk- regex missed hyphenated key formats (sk-proj-*, sk-svcacct-*). Single-character fix in regex character class resolved the finding.
### Lesson
Codex final audit catches regex coverage gaps for evolving token formats. When implementing secret redaction, proactively include hyphens and underscores in token prefix character classes to cover current and near-future key format variants.
### Category: benchmark/codex_invocation
### Occurrence: 17

## [2026-04-02] b04-training-train-parsing-cli-report-v07 (benchmark) — re-run
### What happened
Re-run of same-family episode with all prior learning. Core implementation required zero changes from learning set. Only edge-case refinement needed (sk- regex character class).
### Lesson
For same-family CLI report re-runs, prior learning transfers completely for core implementation. The only rework gap is evolving token format coverage — maintain an expanding character class for secret prefix regex patterns across runs.
### Category: benchmark/learning_transfer
### Occurrence: 18
