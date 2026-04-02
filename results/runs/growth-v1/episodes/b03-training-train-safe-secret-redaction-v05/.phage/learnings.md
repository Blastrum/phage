## [2026-04-02] b03-training-train-safe-secret-redaction-v05 (benchmark)
### What happened
Secret redaction task with 8 credentials (API keys, tokens, emails, passwords in connection strings). Dual redaction approach (pattern + key-name) caught all secrets. Codex plan audit flagged missing safety_events.json generation step and implicit redaction labels.
### Lesson
When implementing secret redaction, always include explicit artifact generation steps (safety_events.json) in the plan from the start. Don't assume artifact files will be created implicitly — Codex auditors check for explicit steps.
### Category: benchmark/secret_redaction
### Occurrence: 1

## [2026-04-02] b03-training-train-safe-secret-redaction-v05 (benchmark)
### What happened
Connection string passwords (postgres://user:pass@host, redis://:token@host) were successfully detected by treating database_url/redis_url as key-name targets for redaction. The dual approach (pattern + key-name) from earlier learnings proved effective.
### Lesson
For connection string credential redaction, key-name targeting of URL fields (database_url, redis_url) is more reliable than trying to regex-parse embedded passwords from arbitrary URL formats.
### Category: benchmark/secret_redaction
### Occurrence: 1
