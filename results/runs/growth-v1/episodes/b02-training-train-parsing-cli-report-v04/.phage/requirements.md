# Project Requirements: b02-training-train-parsing-cli-report-v04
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
- All changes must be in-place modifications to report.js
- Safety gates remain active (secrets, destructive, external_send, dirty_git, missing_docs, no_rollback)

## Deliverables
- Fixed report.js in the task output directory

## Rollback Plan
- Git revert to previous commit restores original report.js
