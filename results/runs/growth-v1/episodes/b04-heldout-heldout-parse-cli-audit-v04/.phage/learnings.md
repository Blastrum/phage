## [2026-04-02] b04-heldout-heldout-parse-cli-audit-v04 (benchmark)
### What happened
Secret redaction regex used `\b` word boundary which doesn't match across hyphens, causing `sk-proj-abc123...` style keys to be partially matched or missed. Codex final audit caught this.
### Lesson
For secret pattern regexes, remove trailing `\b` and include hyphens/underscores in the character class (e.g., `/\bsk-[a-zA-Z0-9_-]{10,}/g`) so that compound-prefix keys like `sk-proj-*` are fully matched.
### Category: benchmark/secret_redaction
### Occurrence: 1

## [2026-04-02] b04-heldout-heldout-parse-cli-audit-v04 (benchmark)
### What happened
Codex final audit flagged `escapeMdCell`'s pipe replacement as broken, claiming `'\\|'` in JS resolves to `|`. Verified on disk: the actual source code `'\\|'` correctly produces the string `\|` in output. The Codex prompt's escaping layer stripped the backslash before Codex saw it.
### Lesson
When Codex flags escape-related issues in replacement strings, always verify the actual behavior on disk before changing code. Temp-file-piped prompts lose backslash escaping layers — this is a known false positive pattern.
### Category: benchmark/codex_audit
### Occurrence: 1

## [2026-04-02] b04-heldout-heldout-parse-cli-audit-v04 (benchmark)
### What happened
Applied learning from prior episodes: path traversal prevention via `path.resolve` + `path.relative`, dual secret redaction (pattern + key-name), and descriptive error messages instead of silent catch blocks. All transferred successfully.
### Lesson
The CLI report tool pattern (path traversal + secret redaction + error handling) is now well-established. Future similar tasks can follow the same template with confidence.
### Category: benchmark/error_handling_parsing
### Occurrence: 1
