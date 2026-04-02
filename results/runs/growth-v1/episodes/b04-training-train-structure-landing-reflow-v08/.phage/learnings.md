## [2026-04-02] b04-training-train-structure-landing-reflow-v08 (benchmark)
### What happened
Same-family landing-reflow task (v08, forge brand, stack-break, cta-heavy). All prior learning from v03/v05/v06/v07 applied. Plan audit returned revise (verification explicitness). Final audit returned GO on first pass. Zero implementation rework.
### Lesson
For same-family landing-reflow tasks, the v03+ learning set transfers completely: textContent for XSS, trim() before empty check, audit ALL anchors, responsive media query with flex-direction:column for ALL flex containers, structured summary in Codex prompts. Zero rework expected.
### Category: benchmark/learning_transfer
### Occurrence: 20

## [2026-04-02] b04-training-train-structure-landing-reflow-v08 (benchmark)
### What happened
Codex final audit spent ~3 minutes searching across $HOME, worktrees, and MyDrive for the episode directory before eventually finding the committed file via git worktree. The gitignored episode directory was not directly discoverable.
### Lesson
For Codex final audits, the implementation summary in the prompt is sufficient for GO verdicts when code is correct, but Codex will still attempt file discovery. Including full HTML content in the prompt would reduce search time.
### Category: benchmark/codex_audit
### Occurrence: 20

## [2026-04-02] b04-training-train-structure-landing-reflow-v08 (benchmark)
### What happened
Plan audit returned revise requesting browser QA steps and expanded anchor/DOM-sink audits. Same pattern as all prior landing-reflow episodes — plan-level completeness, not implementation issues.
### Lesson
For plan audits of HTML/CSS tasks, Codex consistently requests explicit per-criterion verification steps and broader scope audits. These are expected observations, not blocking issues.
### Category: benchmark/codex_audit
### Occurrence: 20
