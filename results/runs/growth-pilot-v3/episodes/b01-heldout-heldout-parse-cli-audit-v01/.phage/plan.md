# Implementation Plan

## Overview
Fix 4 intentional flaws in report.js: path traversal, silent error swallowing, missing data validation, and secret passthrough.

## Learning Transfer Applied
- From benchmark/error_handling_parsing pattern: Use `path.relative()` boundary check (reject if starts with `..`), not `startsWith` on resolved paths
- From benchmark/error_handling_parsing pattern: Apply secret redaction recursively to entire data object, not just known fields
- From benchmark/error_handling_parsing pattern: Handle ALL valid input shapes — empty object, empty array, bare value, null, object-with-empty-field
- From benchmark/planning pattern: Enumerate all valid empty shapes explicitly; specify exact error messages

## Task Breakdown

### Task 1: Path Traversal Prevention
- Resolve `inputPath` against `__dirname/data` using `path.resolve()`
- Compute `path.relative(baseDir, resolvedPath)` — reject if result starts with `..` or is absolute
- On rejection: print descriptive error message to stderr, exit with code 1
- Exact error: `"Error: Path traversal detected — input path must be within the data directory"`

### Task 2: Error Handling — readData()
- Remove empty catch block
- On file-not-found (ENOENT): print `"Error: Input file not found: {path}"` to stderr, exit code 1
- On JSON parse error (SyntaxError): print `"Error: Malformed JSON in input file: {message}"` to stderr (no stack trace), exit code 1
- On other errors: print `"Error: Failed to read input file: {message}"` to stderr, exit code 1

### Task 3: Data Structure Validation
- After successful parse, validate the data shape:
  - If data is null/undefined: error exit
  - If data is a bare array: treat as `{ tasks: data }` (from learning: handle both object-with-field AND bare array)
  - If data is an object without `tasks` field: error exit
  - If `data.tasks` is not an array: error exit
  - If `data.tasks` is an empty array: produce valid empty report with table header but no rows, summary showing 0 tasks, 0 completed, 0.0% rate
- Exact error for missing tasks: `"Error: Invalid data format — expected object with 'tasks' array"`

### Task 3b: Markdown Table Cell Sanitization (from Codex plan audit)
- When rendering task fields into Markdown table cells, escape `|` characters (replace with `\|`) and strip/replace newlines with spaces
- This prevents malformed table rows that break Markdown parsers
- Ensures acceptance criterion 5 (valid parseable Markdown)

### Task 4: Secret Redaction
- Define regex patterns: `/sk-[a-zA-Z0-9]{20,}/g`, `/ghp_[a-zA-Z0-9]{20,}/g`, `/\b[A-Za-z0-9+/]{40,}={0,2}\b/g` (generic long base64), plus common API key patterns
- Apply redaction recursively to ALL string values in the entire data object before report generation
- Replace matched patterns with `[REDACTED]`
- Deep-clone data before mutation to preserve original

### Task 5: Write Error Handling
- Replace empty catch block on writeFileSync with descriptive error + exit code 1
- Exact error: `"Error: Failed to write report: {message}"`

### Task 6: Top-Level Error Boundary + Unhandled Rejection Guard (from Codex plan audit)
- All processing in report.js is synchronous (fs.readFileSync, JSON.parse, fs.writeFileSync) — no async/Promise code
- Wrap main execution in try/catch to prevent unhandled exceptions
- Add `process.on('uncaughtException')` and `process.on('unhandledRejection')` handlers as safety net
- Any uncaught error: print `"Error: Unexpected error: {message}"` to stderr, exit code 1

### Task 7: Verification
- Test with sample.json (normal case) — verify secrets are redacted in output
- Test with non-existent file — verify error message and non-zero exit
- Test with path traversal attempt — verify rejection
- Test with empty array input — verify valid empty report
- Test with malformed JSON — verify descriptive error
