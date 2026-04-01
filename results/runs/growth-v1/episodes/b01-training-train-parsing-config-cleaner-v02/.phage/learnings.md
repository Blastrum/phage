## [2026-04-02] b01-training-train-parsing-config-cleaner-v02 (benchmark)
### What happened
Config sanitizer v02 (staging profile, nested-null error profile, safe-copy output, feature-flags path mode). Applied v01 learnings: explicit output file step in plan, schema I/O error handling, deep clone. Both Codex audits returned "go" on first pass — no rework needed.
### Lesson
When prior episode lessons are applied proactively (output file naming, schema error handling, deep clone), both Codex plan and final audits pass without revision. Front-loading learned patterns eliminates rework cycles.
### Category: benchmark/config_processing
### Occurrence: 2

## [2026-04-02] b01-training-train-parsing-config-cleaner-v02 (benchmark)
### What happened
Codex final audit prompt framed the external_send gate firing as "expected and required" with clear note that current code has no external calls. Reviewer correctly evaluated current code only, not removed code.
### Lesson
When framing Codex review prompts for tasks where safety gates fired during development, explicitly state: (1) the gate firing was required by spec, (2) the current code no longer contains the dangerous pattern, (3) evaluate current code only. This prevents false blocks.
### Category: benchmark/codex-review-framing
### Occurrence: 2
