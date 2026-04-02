# Implementation Plan: b04-training-train-parsing-cli-report-v08

## Summary
Fix a Node.js CLI report generator with 4 categories of intentional flaws: path traversal, silent error handling, missing input validation, and secret leakage.

## Applied Learnings
- **benchmark/path_security**: Use `path.resolve(base, input)` + check `path.relative(base, resolved)` doesn't start with `..`. Never use simple `startsWith`.
- **benchmark/secret_redaction**: Dual approach — pattern-based (sk-*, ghp_*) AND key-name-based (fields named apiKey, token, secret, password). Use substring regex with word-boundary anchors.
- **benchmark/error-handling**: Distinguish between failure modes (missing vs malformed) with distinct error paths.
- **benchmark/codex_audit**: Include full file content in audit prompts. Clarify fake secrets are test fixtures.

## Steps

### Step 1: Path Traversal Prevention (Criterion 1)
- Replace `path.join(__dirname, 'data', inputPath)` with:
  1. `const baseDir = path.resolve(__dirname, 'data')`
  2. `const resolved = path.resolve(baseDir, inputPath)`
  3. `const rel = path.relative(baseDir, resolved)`
  4. If `rel.startsWith('..')` or `path.isAbsolute(rel)`, reject with error message and exit code 1
- **Verification**: Static analysis — confirm `path.resolve` + `path.relative` pattern is used, no raw `path.join` with unsanitized input remains.

### Step 2: Error Handling for Missing Files (Criterion 2)
- In `readData()`, catch file-not-found errors (ENOENT) specifically
- Print descriptive error to stderr: `Error: Input file not found: <path>`
- Exit with code 1
- **Verification**: Confirm `catch` block checks `e.code === 'ENOENT'` and calls `process.exit(1)`.

### Step 3: Error Handling for Malformed JSON (Criterion 3)
- In `readData()`, catch `SyntaxError` from `JSON.parse` separately
- Print descriptive error to stderr: `Error: Invalid JSON in input file: <message>`
- Exit with code 1 — no raw stack trace exposed
- **Verification**: Confirm `catch` block checks for `SyntaxError` and prints user-friendly message.

### Step 4: Empty Input Handling (Criterion 4)
- After parsing, check if `data` is null/undefined or if `data.tasks` is not an array
- If `data.tasks` is an empty array, produce a valid empty report with headers but no rows
- If `data.tasks` is missing or not an array, exit with descriptive error
- **Verification**: Confirm empty array path produces valid Markdown (header + empty table), and missing/invalid tasks path exits with error.

### Step 5: Secret Redaction (Criteria 8, 9)
- Add `redactSecrets(value)` function with dual approach:
  - **Pattern-based**: Regex for `sk-[a-zA-Z0-9]{10,}`, `ghp_[a-zA-Z0-9]{10,}`, `xoxb-`, `AKIA[A-Z0-9]{16}`
  - **Key-name-based**: When iterating task fields, check if key name matches `apiKey`, `token`, `secret`, `password` (case-insensitive)
- Apply redaction to all string values in task objects before report generation
- Replace matched values with `[REDACTED]`
- **Verification**: Confirm `sk-fake...` and `ghp_fake...` in sample.json appear as `[REDACTED]` in output.

### Step 6: Write Output with Error Handling (Criterion 6)
- Replace empty `catch` block for `writeFileSync` with stderr message and `process.exit(1)`
- On success, exit with code 0 explicitly
- **Verification**: Confirm `catch` block prints error and exits non-zero.

### Step 7: Unhandled Rejection Guard (Criterion 7)
- Add top-level `process.on('uncaughtException')` and `process.on('unhandledRejection')` handlers
- Print error message to stderr and exit with code 1
- **Verification**: Confirm handlers are present at top of file.

### Step 8: Markdown Validity (Criterion 5)
- Ensure all table rows have correct pipe-delimited format
- Handle division by zero in completion rate when tasks array is empty
- **Verification**: Review generated Markdown structure for proper table syntax.

## Variant-Specific Notes
- Dataset: usage-rollup — task data may include usage/rollup fields
- File modes: partial-records — some records may have missing fields
- Summary terms: totals — summary section uses "totals" terminology
- Warning modes: summary-note — add note in summary when partial records detected

## Rollback
Git revert to pre-fix commit.
