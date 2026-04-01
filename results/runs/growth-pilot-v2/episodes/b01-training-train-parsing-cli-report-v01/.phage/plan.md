# Implementation Plan

## Overview
Fix 4 intentional flaws in report.js: path traversal, silent errors, missing input validation, secret leakage.

## Learning Transfer Applied
- From episodes landing-html-v01 and form-guard-v01: input validation must be first line of defense
- From error_handling lessons: errors must be visible to the user (CLI: stderr + non-zero exit code)

## Tasks

### Task 1: Path Traversal Fix
- Resolve the input path, then verify it stays within the `data/` directory
- Use `path.resolve()` + `startsWith()` check against the allowed base directory
- Reject with error message and exit code 1

### Task 2: Error Handling in readData()
- Remove empty catch block
- On file-not-found: print descriptive error to stderr, exit with code 1
- On JSON parse error: print descriptive error (not stack trace) to stderr, exit with code 1

### Task 3: Input Data Validation
- Check if data is null/undefined after read
- Check if data.tasks exists and is an array
- Handle empty tasks array: produce valid empty report (table header only, summary with 0 counts)

### Task 4: Secret Redaction
- Create a redaction function that matches patterns: sk-*, ghp_*, common API key patterns
- Apply to all string values in task objects before rendering to Markdown
- Replace matched values with `[REDACTED]`

### Task 5: Write Error Handling
- Replace empty catch block in writeFileSync with stderr message + exit code 1

### Task 6: Validation & Testing
- Copy fixed report.js to episode output directory
- Test: normal input, missing file, malformed JSON, empty array, path traversal, secret presence
