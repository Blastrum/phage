# Implementation Plan: b01-training-train-parsing-cli-report-v02

## Approach
In-place fix of `report.js` addressing all 4 intentional flaws. Learning transfer from form-guard episode: always check the full chain (empty -> format -> sanitization -> display).

## Changes (all in report.js)

### 1. Path Traversal Fix (Lines 16-17)
- Resolve the joined path and verify it stays within `__dirname/data/`
- Use `path.resolve` + startsWith check
- Reject with error message and exit code 1

### 2. Error Handling in readData (Lines 19-26)
- Remove empty catch block
- On file-not-found: print descriptive error, exit(1)
- On JSON parse error: print descriptive error (not stack trace), exit(1)

### 3. Data Structure Validation (Lines 28-49)
- Check if data is null/undefined after readData
- Check if data.tasks exists and is an array
- Empty array: produce valid empty report with 0 tasks, no crash
- Division by zero guard for completion rate

### 4. Secret Redaction (new helper function)
- Regex patterns: `sk-[a-zA-Z0-9]+`, `ghp_[a-zA-Z0-9]+`, generic API key patterns
- Apply to all string values before writing to report
- Replace with `[REDACTED]`

### 5. Write Error Handling (Lines 57-62)
- Remove empty catch block
- Print error message and exit(1) on write failure

### 6. Main Flow Hardening
- Validate process.argv[2] exists
- Wrap main flow to ensure proper exit codes
- Exit 0 explicitly on success

## Risk Assessment
- Low risk: single file, no external dependencies
- Rollback: git revert
