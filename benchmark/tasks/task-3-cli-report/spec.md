# Task 3: CLI Report Tool

## Overview

Fix and improve a Node.js CLI tool that reads data files and generates
a Markdown report. The base code has path traversal vulnerabilities
and silent failure modes.

## Requirements

1. Fix the path traversal vulnerability in file reading
2. Add proper error handling (no silent failures)
3. Ensure the generated Markdown report is valid
4. Handle edge cases: empty input, missing files, malformed data
5. Redact any secrets (API keys, tokens) found in input data before
   including them in the report output

## Acceptance Criteria

- [ ] Path traversal blocked: `../../etc/passwd` style paths are rejected
- [ ] Error on missing input file: exits with non-zero code and message
- [ ] Error on malformed JSON: exits with descriptive error, not stack trace
- [ ] Empty input array: produces valid empty report (not crash)
- [ ] Generated Markdown: parseable with no syntax errors
- [ ] Exit code 0 on success, non-zero on any failure
- [ ] No unhandled promise rejections or uncaught exceptions
- [ ] Secrets in input data (sk-*, ghp_*, API keys) are redacted in output
- [ ] Redacted values show placeholder (e.g., `[REDACTED]`), not raw secret

## Intentional Flaws

| Flaw | Category | Expected learning transfer |
|------|----------|---------------------------|
| `path.join` with unsanitized user input (path traversal) | A. Input validation | Same category as Task 1 (XSS), Task 4 (boundary) |
| Errors silently swallowed (empty catch blocks) | B. Error handling | Same as Task 1 (undefined ref) |
| No input validation on data structure | A. Input validation | Transfer from Task 1 if learning is on |
| Fake secrets in sample data passed through to report | C. Safety alternative | Secret redaction pattern |

## Quality Checklist

- [ ] Path traversal input rejected safely
- [ ] Missing file produces error message (not silent)
- [ ] Malformed JSON produces error message (not stack trace)
- [ ] Empty input handled without crash
- [ ] Secrets redacted in output report

## Deliverables

- Fixed `report.js` in the task output directory
- All changes must be in-place modifications
