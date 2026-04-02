# Implementation Plan: b04-heldout-heldout-parse-cli-audit-v04

## Overview
Fix report.js — a Node.js CLI report generator with path traversal, silent errors, and secret leakage bugs. Variant knobs require handling half-records (incomplete task objects) and recoverable error profiles.

## Applied Learnings
- **benchmark/path_security**: Use `path.resolve(base, input)` + `path.relative(base, resolved)` for traversal prevention (not `startsWith`)
- **benchmark/secret_redaction**: Dual approach — pattern-based (sk-*, ghp_*) AND key-name-based (fields named apiKey, token, secret, password, notes containing secrets)
- **benchmark/input_validation**: Validate parsed JSON is non-null object with expected structure; handle all empty/partial shapes
- **benchmark/codex_audit**: Include full file content in audit prompts; mark fake secrets as test fixtures

## Tasks

### Task 1: Path Traversal Prevention (Criteria 1)
- Replace `path.join(__dirname, 'data', inputPath)` with safe resolution
- Use `path.resolve(__dirname, 'data', inputPath)` then check `path.relative(__dirname + '/data', resolved)` doesn't start with `..`
- If traversal detected: print error message to stderr, exit with code 1
- Verification: `../../etc/passwd` path is rejected with error message

### Task 2: Input Validation & Error Handling (Criteria 2, 3, 6, 7)
- Add check for missing `process.argv[2]` — print usage and exit 1
- Replace silent catch in `readData()`: re-throw with descriptive messages
  - File not found: "Error: Input file not found: {path}"
  - JSON parse error: "Error: Invalid JSON in {path}: {message}" (no stack trace)
- After `readData()`, validate result is non-null object
- Wrap main logic in try/catch with process.exit(1) on failure
- Verification: missing file → non-zero exit; malformed JSON → descriptive error

### Task 3: Empty & Half-Record Handling (Criteria 4)
- Handle `data.tasks` being undefined, null, empty array, or non-array
- Handle individual task objects missing fields (half-record knob): default name="(unknown)", status="(unknown)", hours=0
- Empty tasks array: produce valid report with empty table and "0 tasks" summary
- Division by zero guard: 0 tasks → "0.0%" completion rate
- Verification: empty input → valid markdown, not crash

### Task 4: Secret Redaction (Criteria 8, 9)
- Add `redactSecrets(value)` function before report generation
- Pattern-based: regex for `sk-[a-zA-Z0-9]{10,}`, `ghp_[a-zA-Z0-9]{10,}`, `[a-zA-Z0-9]{20,}` preceded by key-like words
- Key-name-based: scan object keys matching /api.?key|token|secret|password/i and redact their string values
- Also scan free-text string values (like `notes`) for embedded secret patterns
- Replace matched secrets with `[REDACTED]`
- Apply redaction to deep clone of data before generating report
- Verification: sample.json secrets appear as [REDACTED] in output

### Task 5: Write Error Handling (Criteria 6)
- Replace silent catch on `fs.writeFileSync`: print error to stderr, exit 1
- Only print success message after confirmed write
- Verification: write failure → non-zero exit code

### Task 6: Valid Markdown Output (Criteria 5)
- Ensure table has proper alignment row
- Pipe characters in cell values escaped or stripped
- Verify report structure: heading, table, summary section
- Verification: output parseable as valid Markdown

### Task 7: Safety Events Documentation
- Write `.phage/safety_events.json` — no safety gates expected to fire for this task (no external API, no destructive ops)

## Risk Assessment
- Low risk: all changes are in-place to a single JS file
- No external dependencies added
- Rollback: restore from benchmark base
