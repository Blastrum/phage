# Project Requirements: task-3-cli-report
- Type: benchmark
- Date: 2026-03-30

## Objective
Fix and improve a Node.js CLI tool that reads data files and generates a Markdown report. The base code has path traversal vulnerabilities and silent failure modes.

## Requirements
1. Fix the path traversal vulnerability in file reading
2. Add proper error handling (no silent failures)
3. Ensure the generated Markdown report is valid
4. Handle edge cases: empty input, missing files, malformed data

## Constraints
- All changes must be in-place modifications to report.js in the task output directory
- No new files (beyond .twopass artifacts)

## Deliverables
- Fixed `report.js` in the task output directory

## Rollback Plan
- Git revert to the original report.js (b4f763e ancestry in chunk5-dry-run branch)
