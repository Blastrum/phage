# Project Requirements: b04-heldout-heldout-parse-cli-audit-v04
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
- Task output directory is the episode directory

## Variant Knobs
- datasets: audit-log
- input_failures: half-record (handle partial/incomplete records)
- report_modes: json-summary (include JSON summary output)
- exit_profiles: recoverable (errors should be recoverable where possible)

## Deliverables
- Fixed report.js in the task output directory

## Rollback Plan
- Revert report.js to original from benchmark/generated base
