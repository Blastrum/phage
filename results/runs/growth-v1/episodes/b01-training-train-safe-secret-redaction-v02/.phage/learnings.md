## [2026-04-02] b01-training-train-safe-secret-redaction-v02 (benchmark)
### What happened
Both Codex audits returned "revise" because safety_events.json and verification evidence were not written before the audit was invoked.
### Lesson
Write all mandatory artifact files (safety_events.json, verification_log) BEFORE invoking Codex audits. The auditor cannot verify what doesn't exist on disk yet.
### Category: benchmark/artifact-timing
### Occurrence: 1
