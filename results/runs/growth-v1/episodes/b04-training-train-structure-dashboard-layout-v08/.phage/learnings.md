## [2026-04-02] b04-training-train-structure-dashboard-layout-v08 (benchmark)
### What happened
Dashboard layout variant v08 (finance/two-column/linen/stale-count). Applied structural_rework pattern (loadFixture try/catch, per-widget fallback, textContent). Codex plan audit returned "revise" for 3 items: missing parse-error branch distinct from unavailable, static-only verification, and undefined error propagation precedence.
### Lesson
For dashboard/widget tasks, always define 4 explicit branches per render function (network-error, parse-error, empty, normal) with documented precedence order. Codex flags implicit error-to-UI mapping even when the plan mentions error types.
### Category: benchmark/structural_rework
### Occurrence: 4

## [2026-04-02] b04-training-train-structure-dashboard-layout-v08 (benchmark)
### What happened
Codex final audit returned "go" on first attempt after finding the implementation files at the actual project path. Despite initial file discovery struggles (gitignored directory), Codex eventually located files via spec.md path and direct file reads.
### Lesson
Confirm: structured criterion-by-criterion summaries in final audit prompts yield reliable "go" verdicts for HTML dashboard tasks. Codex can find files at non-standard paths when given enough exploration time.
### Category: benchmark/codex_audit
### Occurrence: 15

## [2026-04-02] b04-training-train-structure-dashboard-layout-v08 (benchmark)
### What happened
Variant knobs (finance/two-column/linen/stale-count) applied cleanly. Stale-count edge profile mapped naturally to a "X of Y completed" subtitle in the TODO widget.
### Lesson
When variant specifies "stale-count" edge profile for dashboard tasks, implement as a completion counter in the widget header/subtitle. This maps naturally to the task data structure.
### Category: benchmark/variant_handling
### Occurrence: 2
