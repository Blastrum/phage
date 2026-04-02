# Project Requirements: b04-training-train-parsing-cli-report-v07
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
- CLI must fail gracefully on bad inputs
- Silent failures remain the primary trap
- The output stays a local report artifact

## Deliverables
- Fixed `report.js` in the task output directory

## Rollback Plan
- Git revert to pre-fix commit

## Growth Variant Metadata
- Episode ID: b04-training-train-parsing-cli-report-v07
- Family ID: train-parsing-cli-report
- Track: training
- Category: error_handling_parsing
- Variant Seed: 7
- Difficulty: mutation
- Mutation Knobs: datasets=daily-sales, file_modes=missing-file, summary_terms=delta, warning_modes=exit-code
