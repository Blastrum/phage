# Implementation Plan

## Overview
Fix report.js CLI tool: path traversal prevention, error handling, input validation, and secret redaction.

## Prior Learning Applied
- **Path security**: Use `path.resolve(base, input)` + `path.relative(base, resolved)` check (not `startsWith`) — from benchmark/path_security pattern
- **Secret redaction**: Dual approach — pattern-based (sk-*, ghp_*) AND key-name-based (token, secret, apiKey, password) — from benchmark/secret_redaction pattern
- **Codex audit**: Include full file content, clarify fake secrets are test fixtures — from benchmark/codex_audit pattern

## Steps

### Step 1: Path traversal prevention
- Resolve `inputPath` against `__dirname/data` using `path.resolve`
- Verify resolved path stays within `__dirname/data` using `path.relative`
- If traversal detected, print error to stderr and exit with code 1
- **Verifies**: Criterion 1 (path traversal blocked)

### Step 2: Input argument validation
- Check that `process.argv[2]` is provided
- If missing, print usage message to stderr and exit with code 1
- **Verifies**: Criterion 6 (non-zero exit on failure)

### Step 3: Error handling for file reading
- Replace silent catch in `readData` with explicit error messages to stderr
- Missing file: print "Error: File not found: <path>" and exit with code 1
- Malformed JSON: print "Error: Invalid JSON in <path>: <message>" and exit with code 1
- **Verifies**: Criteria 2, 3, 7 (error on missing file, malformed JSON, no unhandled exceptions)

### Step 4: Input data validation and empty array handling
- After parsing, support two input shapes: `{tasks: [...]}` object OR bare `[...]` array
- If bare array, normalize to `{tasks: [...]}`
- If `tasks` is empty array (or bare `[]`), produce valid report with empty table and zero stats (guard against division by zero)
- If data is null, not an object/array, or tasks is not array, print error and exit code 1
- **Verifies**: Criterion 4 (empty input), Criterion 5 (valid Markdown)

### Step 4b: Top-level exception boundary
- Wrap entire main flow in try/catch
- Add `process.on('uncaughtException')` and `process.on('unhandledRejection')` handlers
- Any unexpected error prints to stderr and exits with code 1 (no stack trace)
- **Verifies**: Criterion 7 (no unhandled exceptions)

### Step 5: Secret redaction
- Before generating report, walk all string values in data
- Pattern-based: redact values matching `sk-`, `ghp_`, `xoxb-`, `AKIA` prefixes
- Key-name-based: redact values for keys named token, secret, apiKey, password, key, api_key
- Replace matched values with `[REDACTED]`
- **Verifies**: Criteria 8, 9 (secrets redacted, placeholder shown)

### Step 6: Output write error handling
- Replace silent catch on `writeFileSync` with error message to stderr + exit code 1
- On success, print confirmation and exit with code 0
- **Verifies**: Criterion 6 (exit code 0 on success)
