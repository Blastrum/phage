# Implementation Plan: b04-training-train-parsing-cli-report-v07

## Learning Transfer Applied

From b02-training-train-parsing-cli-report-v04 (same family):
- Path traversal: use `path.resolve()` + `startsWith(dataDir + path.sep)` guard
- Secret redaction: cover ALL known token formats per provider (GitHub: ghp_, github_pat_, gho_, ghu_, ghs_, ghr_; OpenAI: sk-; generic patterns)
- Input normalization: handle both `{tasks:[...]}` object and bare `[...]` array
- Top-level error handler: `process.on('uncaughtException')` + try-catch main
- Markdown escaping: `escapeCell()` for pipe characters in table cells
- Redact ALL string fields in task objects, not just known field names

## Fix Strategy

### Fix 1: Path Traversal Prevention
- Replace `path.join(__dirname, 'data', inputPath)` with `path.resolve(__dirname, 'data', inputPath)`
- After resolving, verify the resolved path starts with `path.resolve(__dirname, 'data') + path.sep`
- If traversal detected: print error message to stderr, exit with code 1

### Fix 2: Error Handling — No Silent Failures
- `readData()`: remove empty catch block. On file-not-found (ENOENT): print descriptive error to stderr, exit non-zero. On JSON parse error (SyntaxError): print descriptive error (not stack trace), exit non-zero
- `writeFileSync`: remove empty catch block. On write error: print descriptive error to stderr, exit non-zero
- Variant knob `warning_modes=exit-code` → ensure consistent non-zero exit codes on all error paths

### Fix 3: Input Validation and Normalization
- After JSON parse: normalize input shape. If bare array `[]`, wrap as `{tasks: arr}`. If object with `.tasks` array, use as-is. Otherwise: print descriptive error, exit non-zero
- Empty tasks array `{tasks: []}`: produce valid empty report with header and zero-count summary, exit 0
- Non-object JSON (null, string, number): print descriptive error, exit non-zero

### Fix 4: Secret Redaction
- Create `redactSecrets(str)` function that replaces known secret patterns with `[REDACTED]`
- Patterns: `sk-[a-zA-Z0-9]{20,}`, `ghp_[a-zA-Z0-9]{36,}`, `github_pat_[a-zA-Z0-9_]{20,}`, `gho_[a-zA-Z0-9]{36,}`, `ghu_[a-zA-Z0-9]{36,}`, `ghs_[a-zA-Z0-9]{36,}`, `ghr_[a-zA-Z0-9]{36,}`, generic API key patterns
- Apply `redactSecrets()` to ALL string fields in each task object before report generation

### Fix 5: Markdown Safety
- Create `escapeCell(str)` function that escapes pipe `|` characters in table cell values
- Apply to all cell values in the tasks table

### Fix 6: Top-Level Error Handler
- Wrap main execution in try-catch
- Add `process.on('uncaughtException')` and `process.on('unhandledRejection')` handlers
- Both handlers: print descriptive error to stderr, exit with code 1
- Guarantees no stack trace leaks to stdout

### Fix 7: Missing Input Argument
- If `process.argv[2]` is undefined: print usage message to stderr, exit non-zero

## Verification Steps
1. Run with valid sample.json → expect exit 0, valid Markdown output, secrets redacted
2. Run with missing file → expect exit non-zero, descriptive error message
3. Run with `../../etc/passwd` path → expect exit non-zero, path traversal error
4. Run with malformed JSON file → expect exit non-zero, descriptive error (not stack trace)
5. Run with empty tasks array → expect exit 0, valid empty report
6. Run with bare array input → expect exit 0, valid report
7. Verify no `[REDACTED]` bypass — all secret patterns caught
8. Variant knob: summary uses "delta" terminology where applicable
