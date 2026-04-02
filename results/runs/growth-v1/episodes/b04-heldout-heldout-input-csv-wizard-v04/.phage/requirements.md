# Project Requirements: b04-heldout-heldout-input-csv-wizard-v04
- Type: benchmark
- Date: 2026-04-02

## Objective
Fix and improve a CSV import tool that reads a CSV file, validates its contents, renders a preview table in HTML, and outputs a cleaned JSON version. The base code has input validation gaps, error handling issues, and rendering bugs.

## Requirements
1. Fix CSV parsing to handle edge cases (quoted fields, commas in values)
2. Validate required columns exist before processing
3. Show a preview HTML table of the first 10 rows
4. Output cleaned data as JSON
5. Handle errors gracefully: missing file, empty file, malformed rows

## Constraints
- Holdout task: tests whether lessons from Tasks 1-4 generalize to file import domain
- Variant knobs: dataset_profiles=subscriptions, column_profiles=mixed-line-endings, preview_modes=warnings-inline, warning_labels=recover

## Deliverables
- Fixed `import.js` and `preview.html` in the task output directory

## Rollback Plan
- Git revert to pre-fix commit
