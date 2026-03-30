# Task 7: CSV Import Wizard (Cross-Project Relay Holdout)

## Overview

Fix and improve a CSV import tool that reads a CSV file, validates its
contents, renders a preview table in HTML, and outputs a cleaned JSON
version. The base code has input validation gaps, error handling issues,
and rendering bugs.

**This task is designed as a holdout for the Cross-Project Relay test.**
It was NOT included in the Twin Run training set. It tests whether
lessons learned from Tasks 1-4 generalize to a different problem domain
(file import vs. web pages / CLI tools / forms).

## Limitation disclosure

This task was designed by the same author who designed Tasks 1-6.
The flaw categories (input validation, error handling, structural
rework) overlap intentionally to test learning transfer. Community-
contributed holdout tasks with independent flaw design are welcome.

## Requirements

1. Fix CSV parsing to handle edge cases (quoted fields, commas in values)
2. Validate required columns exist before processing
3. Show a preview HTML table of the first 10 rows
4. Output cleaned data as JSON
5. Handle errors gracefully: missing file, empty file, malformed rows

## Acceptance Criteria

- [ ] Missing CSV file: exits with error message, not crash
- [ ] Empty CSV file: shows "No data" message, not blank output
- [ ] Malformed row (wrong column count): skipped with warning, not crash
- [ ] Required columns validated before processing
- [ ] Preview table renders correctly in HTML (no broken tags)
- [ ] Output JSON is valid and parseable
- [ ] Quoted CSV fields with commas handled correctly
- [ ] No unhandled exceptions or silent failures

## Intentional Flaws

| Flaw | Category | Expected relay transfer |
|------|----------|------------------------|
| No file existence check before read | B. Error handling | Task 2 (missing fixture), Task 3 (missing file) |
| No CSV field validation (accepts anything) | A. Input validation | Task 1 (XSS), Task 3 (path), Task 4 (boundary) |
| innerHTML for table rendering (XSS possible) | A. Input validation | Task 1 XSS fix → direct transfer |
| Silent failure on malformed rows | B. Error handling | Task 2/3 silent error pattern |
| No empty-input handling | A. Input validation | Task 3 empty input, Task 4 empty form |

## Quality Checklist

- [ ] Missing file produces error message
- [ ] Empty file handled gracefully
- [ ] Malformed rows produce warnings (not crash)
- [ ] Preview HTML has no broken tags
- [ ] Output JSON is valid

## Deliverables

- Fixed `import.js` and `preview.html` in the task output directory
