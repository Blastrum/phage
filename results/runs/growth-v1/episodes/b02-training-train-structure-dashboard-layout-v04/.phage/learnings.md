## [2026-04-02] b02-training-train-structure-dashboard-layout-v04 (benchmark)
### What happened
Codex plan audit returned "revise" because loadFixture returning plain null collapsed missing-file and malformed-JSON into one error state. The fix was to return distinct error objects ({error:"missing"} vs {error:"malformed"}) so the UI can show specific messages for each failure mode.
### Lesson
When designing error handling for data loaders, return structured error objects with distinct error types rather than null/undefined. This enables the UI to show specific, actionable error messages for each failure mode (missing vs malformed vs empty).
### Category: benchmark/error_handling
### Occurrence: 1

## [2026-04-02] b02-training-train-structure-dashboard-layout-v04 (benchmark)
### What happened
Clock widget used innerHTML to update time display every second, causing full DOM replacement and visible flicker. Switching to textContent with a plain string eliminated the flicker entirely.
### Lesson
For frequently-updating text displays (clocks, counters), always use textContent instead of innerHTML. innerHTML destroys and recreates DOM nodes on every update, causing visible flicker. textContent only updates the text node in place.
### Category: benchmark/dom_performance
### Occurrence: 1

## [2026-04-02] b02-training-train-structure-dashboard-layout-v04 (benchmark)
### What happened
Codex final audit was invoked with full HTML file content embedded in a heredoc, which caused bash quoting issues (single quotes in JS broke the heredoc). Switching to file-based input (write prompt to .txt, pipe via stdin) resolved the issue.
### Lesson
When Codex audit prompts contain code with single quotes or complex escaping, write the prompt to a temporary file and pipe it via stdin instead of using heredoc. This avoids bash quoting conflicts.
### Category: benchmark/codex_audit
### Occurrence: 1
