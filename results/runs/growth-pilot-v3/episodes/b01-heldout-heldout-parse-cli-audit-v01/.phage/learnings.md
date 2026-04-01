## [2026-04-02] b01-heldout-heldout-parse-cli-audit-v01 (benchmark)
### What happened
CLI report tool had 4 intentional flaws: path traversal, silent error swallowing, no data validation, secrets passed through. Codex plan audit caught 2 gaps (MD cell escaping, unhandledRejection). Codex final audit flagged pipe escaping as broken — verified as false positive caused by Markdown code block escaping in the review payload.
### Lesson
When sending code containing backslash-escaped characters to Codex review inside a Markdown code block, the backslashes may be consumed by the Markdown parser. For escapeCell-type functions, verify the actual runtime behavior independently rather than trusting the review verdict on string escaping.
### Category: benchmark/tooling
### Occurrence: 1

## [2026-04-02] b01-heldout-heldout-parse-cli-audit-v01 (benchmark)
### What happened
Heldout task in same family as training cli-report-v01. Learning transfer from prior episodes was effective: path.relative() boundary check, recursive redactDeep, bare-array handling, and empty-array zero-division guard were all applied from the start without needing Codex to flag them.
### Lesson
For repeated task families (same fixture, different variant), learning transfer eliminates the most common first-pass mistakes. The primary value of Codex audits shifts from catching known patterns to catching presentation-layer issues (MD escaping, cell sanitization) and edge cases in the review pipeline itself.
### Category: benchmark/error_handling_parsing
### Occurrence: 1
