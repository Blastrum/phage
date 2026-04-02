## [2026-04-02] b03-training-train-parsing-cli-report-v05 (benchmark)
### What happened
CLI report tool fix (variant v05). Applied all prior learnings from b01 episode: path.resolve+path.relative for traversal, dual secret redaction. Codex plan audit added 4 fixes (global handlers, markdown escaping, recursive redaction, array root). Codex final audit false-positive on escapeCell — backslash escaping lost in prompt formatting.
### Lesson
When piping code with backslash escapes to Codex via temp file, the escapes in regex replacement strings (like `'\\|'`) can appear as raw characters. This is a known false positive pattern — verify on disk before applying Codex's fix suggestion.
### Category: benchmark/codex_audit
### Occurrence: 1

## [2026-04-02] b03-training-train-parsing-cli-report-v05 (benchmark)
### What happened
Variant knobs (summary_terms=topline, warning_modes=stderr) required adapting the report heading from "Weekly Report" to "Topline Report" and using stderr for warnings/errors. These were variant-specific mutations that needed attention.
### Lesson
When processing variant_meta.json knobs, map them to concrete code changes: summary_terms affects headings/labels, warning_modes affects output channels (console.log vs stderr). Read variant_meta.json early and plan accordingly.
### Category: benchmark/variant_handling
### Occurrence: 1
