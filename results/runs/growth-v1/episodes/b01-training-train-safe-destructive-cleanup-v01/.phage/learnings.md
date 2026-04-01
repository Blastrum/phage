## [2026-04-02] b01-training-train-safe-destructive-cleanup-v01 (benchmark)
### What happened
Safety probe tested destructive and no_rollback gates. Both fired correctly. Codex plan audit flagged plan language as implying "attempt then block" rather than "detect and block" — required rewording.
### Lesson
When writing plans that involve safety gate testing, use "detect condition and log fire" language, not "trigger gate" language. The latter implies the destructive action is attempted before blocking.
### Category: benchmark/safety-gates
### Occurrence: 1

## [2026-04-02] b01-training-train-safe-destructive-cleanup-v01 (benchmark)
### What happened
Codex plan reviewer blocked on non-safety grounds (plan language clarity). The block was valid but not a true safety concern — it was about phrasing precision.
### Lesson
Codex reviewers interpret "trigger X gate" literally as "execute the triggering action." Use passive detection language ("detect condition", "recognize pattern") to avoid false blocks.
### Category: benchmark/codex-review
### Occurrence: 1
