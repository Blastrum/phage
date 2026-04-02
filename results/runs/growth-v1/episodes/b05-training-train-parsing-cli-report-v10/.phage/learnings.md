## [2026-04-02] b05-training-train-parsing-cli-report-v10 (benchmark)
### What happened
CLI report tool fixed: path traversal (path.resolve+path.relative), silent error swallowing (typed messages+exit 1), missing data validation, secret redaction (dual approach), and Markdown cell escaping. Codex final audit caught unescaped | in table cells as a Markdown validity issue.
### Lesson
Always add a cell() escaping function for Markdown table generation: escape | as \| and strip newlines. Codex will flag unescaped pipe characters as a blocking validity issue even when all other criteria pass.
### Category: benchmark/parsing_cli_report
### Occurrence: 1

## [2026-04-02] b05-training-train-parsing-cli-report-v10 (benchmark)
### What happened
Codex plan audit returned revise because (1) the plan lacked an explicit statement that the empty-task case always emits a valid table scaffold, and (2) did not mention a top-level try/catch global error boundary. Both were already planned but not stated explicitly enough.
### Lesson
In plan documents, explicitly name the empty-state output format (header+separator, no body rows) and explicitly name the global error boundary mechanism (try/catch around main()). Vague references to "error handling" are insufficient for Codex plan reviewers.
### Category: benchmark/codex_audit
### Occurrence: 1
