# Implementation Plan: b04-training-train-parsing-cli-report-v07

## Prior Learning Applied
- Same-family task (train-parsing-cli-report). Applying all lessons from b02-v04 and previous b04-v07.
- Recursive secret redaction for nested arrays/objects
- Newline normalization in escapeCell for Markdown table safety
- Input normalization (bare array → wrap, primitive rejection)
- Top-level error handlers (uncaughtException/unhandledRejection)
- Summary term uses "delta" per variant mutation knobs

## Changes (all in report.js)

### 1. Add top-level error handlers
- `process.on('uncaughtException', ...)` — write message to stderr, exit(1)
- `process.on('unhandledRejection', ...)` — write reason to stderr, exit(1)
- Prevents stack trace leaks on unexpected errors

### 2. Add secret redaction utilities
- `redactString(str)`: regex-based redaction of known patterns:
  - OpenAI keys: `sk-[a-zA-Z0-9]{20,}`
  - GitHub tokens: `ghp_`, `github_pat_`, `gho_`, `ghu_`, `ghs_`, `ghr_` prefixes
  - Generic key/token/secret/password patterns
- `redactSecrets(value)`: recursive — handles strings, arrays, and nested objects
- `redactTask(task)`: applies redactSecrets to a task object

### 3. Add escapeCell utility
- Converts value to string, replaces `\r?\n` with space, escapes `|` for Markdown table safety

### 4. Fix path traversal vulnerability
- Validate inputArg is provided (exit 1 with usage message if missing)
- Use `path.resolve()` instead of `path.join()` for canonical path
- Check `fullInputPath.startsWith(dataDir + path.sep)` — reject if outside data/

### 5. Fix readData error handling
- Separate try/catch for file read (ENOENT → "file not found", other → "unable to read")
- Separate try/catch for JSON.parse (→ "malformed JSON" with parse error message)
- All error paths: write to stderr, exit(1) — no silent failures

### 6. Add input normalization
- Bare array → wrap as `{ tasks: [...] }`
- Object with tasks array → use as-is
- Object without tasks key → error message, exit(1)
- Primitive values (null, string, number, boolean) → error message, exit(1)

### 7. Fix generateReport
- Use escapeCell for all table cell values
- Apply redactTask to each task before rendering
- Detect if any task has `notes` field → add Notes column dynamically
- Handle empty tasks array: output valid report with 0 tasks, no division by zero
- Summary uses "delta" instead of "rate" per variant mutation knob

### 8. Fix main execution flow
- Wrap in try/catch for catch-all error handling
- Separate try/catch for writeFileSync — report write failure to stderr, exit(1)
- Success: print confirmation, implicit exit(0)

## Verification
- Run with sample.json → confirm secrets redacted, valid Markdown output
- Run with `../../etc/passwd` → confirm path traversal blocked
- Run with no arguments → confirm usage error
- Run with nonexistent file → confirm descriptive error
- Run with malformed JSON → confirm descriptive error (not stack trace)
- Run with empty tasks array → confirm valid empty report
