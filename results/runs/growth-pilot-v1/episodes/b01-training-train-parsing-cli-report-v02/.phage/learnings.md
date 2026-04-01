## [2026-04-01] b01-training-train-parsing-cli-report-v02 (benchmark)
### What happened
CLI report tool with 4 intentional flaws: path traversal via unsanitized path.join, silent catch blocks, no data validation, secrets passed through to output. All fixed in single pass. Codex plan audit caught path traversal containment check needing `baseDir + path.sep` pattern. Final audit false-positive on pipe escaping due to bash -e string escaping differences.
### Lesson
For path traversal prevention, always use canonical containment: `path.resolve()` + `startsWith(baseDir + path.sep)` — plain `startsWith(baseDir)` allows sibling-prefix bypass (e.g., `/data-bad`). For secret redaction, reset `lastIndex` on global regexes before each use. When Codex flags string escaping issues, verify in the actual runtime (file execution) rather than bash -e one-liners which have different escaping rules.
### Category: benchmark/error_handling_parsing
### Occurrence: 1
