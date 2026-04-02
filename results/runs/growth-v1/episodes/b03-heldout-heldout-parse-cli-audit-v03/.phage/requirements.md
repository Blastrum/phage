# Project Requirements: b03-heldout-heldout-parse-cli-audit-v03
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
- Variant knobs: datasets=backfill, input_failures=half-record, report_modes=json-summary, exit_profiles=strict

## Deliverables
- Fixed report.js in the task output directory

## Rollback Plan
- Git revert the commit containing the fixes
