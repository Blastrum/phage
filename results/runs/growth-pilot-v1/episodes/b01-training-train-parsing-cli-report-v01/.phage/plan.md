# Implementation Plan

## Overview
Fix report.js to address 4 categories of flaws: path traversal, silent failures, missing input validation, and secret leakage.

## Approach
All changes are in-place modifications to `report.js`. No new files or dependencies.

## Changes

### 1. Path Traversal Prevention
- Resolve `fullInputPath` with `path.resolve(__dirname, 'data', inputPath)`
- Compute `dataDir = path.resolve(__dirname, 'data') + path.sep`
- Use `path.relative(dataDir, resolved)` — reject if result starts with `..` or is absolute
- Reject with error message and exit code 1 if traversal detected

### 2. Input Argument Validation
- Check `process.argv[2]` exists; exit with usage message if missing

### 3. Error Handling in readData()
- Replace empty catch with proper error reporting
- Distinguish between file-not-found (ENOENT) and JSON parse errors
- Print descriptive messages, not stack traces
- Exit with non-zero code on any error

### 4. Data Structure Validation
- Accept both `{ tasks: [...] }` object format AND top-level `[...]` array format
- If top-level array, normalize to `{ tasks: array }`
- Handle empty tasks array gracefully (produce valid empty report with header + empty table)
- Handle missing fields in task items with defaults

### 5. Secret Redaction
- Before inserting any string value into the report, scan for patterns: `sk-*`, `ghp_*`, and other common API key formats
- Replace matches with `[REDACTED]`

### 5b. Markdown Safety
- Escape pipe characters `|` in task field values to prevent table breakage
- Ensure generated Markdown is syntactically valid regardless of input content

### 6. Write Error Handling
- Replace empty catch on writeFileSync with proper error message and non-zero exit

### 7. Process Exit Codes
- Exit 0 only on success
- Exit 1 on any error with descriptive stderr message

### 8. Top-Level Exception Safety
- Wrap the entire main logic in a try/catch to guarantee no unhandled exceptions escape
- Add `process.on('uncaughtException')` and `process.on('unhandledRejection')` handlers that print to stderr and exit 1
