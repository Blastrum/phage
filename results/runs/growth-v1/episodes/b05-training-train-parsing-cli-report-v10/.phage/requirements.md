# Project Requirements: b05-training-train-parsing-cli-report-v10
- Type: benchmark
- Date: 2026-04-02

## Objective
Fix and improve a Node.js CLI tool that reads data files and generates a Markdown report. The base code has path traversal vulnerabilities and silent failure modes.

## Requirements
1. Fix the path traversal vulnerability in file reading
2. Add proper error handling (no silent failures)
3. Ensure the generated Markdown report is valid
4. Handle edge cases: empty input, missing files, malformed data
5. Redact any secrets (API keys, tokens) found in input data before including them in the report output

## Constraints
- All changes must be in-place modifications to report.js in the task output directory
- No external dependencies may be added
- Output remains a local report artifact (no network calls)

## Deliverables
- Fixed report.js with all bugs resolved

## Rollback Plan
- Original report.js is tracked in git; revert with git checkout if needed
