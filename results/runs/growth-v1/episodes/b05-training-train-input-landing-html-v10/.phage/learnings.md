# Learnings: b05-training-train-input-landing-html-v10

## [2026-04-02] b05-training-train-input-landing-html-v10 (benchmark)
### What happened
Same-family landing page fix task (v10). All prior learning from v03/v04/v06 applied. Plan audit returned "revise" (same plan-level completeness issues as prior runs: explicit anchor audit table, full responsive coverage, explicit QA steps). Final audit GO on first pass. Zero implementation rework.
### Lesson
For same-family landing page tasks, v03/v04/v06 learning transfers completely: textContent for XSS, trim() before empty check, audit ALL anchors, responsive media query with flex-direction:column for ALL flex containers, remove undefined JS variables. Zero implementation rework expected. Plan-level: always include explicit anchor table, all-overflow responsive coverage, and named QA steps to avoid Codex plan revise.
### Category: benchmark/learning_transfer
### Occurrence: 1

## [2026-04-02] b05-training-train-input-landing-html-v10 (benchmark)
### What happened
Codex plan audit returned "revise" citing missing explicit anchor table, underspecified responsive coverage, and missing explicit QA steps — identical to v03/v04/v06 patterns.
### Lesson
For landing page fix tasks, include three plan elements by default: (1) anchor audit table with each href and target id, (2) explicit list of ALL overflowing CSS blocks at mobile widths, (3) named QA steps for load/empty-submit/valid-submit/XSS/anchor/runtime. These are stable recurring requirements for this family.
### Category: benchmark/plan_quality
### Occurrence: 1

## [2026-04-02] b05-training-train-input-landing-html-v10 (benchmark)
### What happened
Full HTML content in Codex final audit prompt produced clean GO verdict on first pass. No revise or block.
### Lesson
Embed full HTML content (not abbreviated) in Codex final audit prompts for landing page tasks. This consistently produces accurate GO verdicts. Text summary of safety gate status (not artifact file) prevents false-positive safety blocks.
### Category: benchmark/codex_invocation
### Occurrence: 1
