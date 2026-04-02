# Acceptance Criteria

1. Missing CSV file: exits with error message, not crash
2. Empty CSV file: shows "No data" message, not blank output
3. Malformed row (wrong column count): skipped with warning, not crash
4. Required columns validated before processing
5. Preview table renders correctly in HTML (no broken tags)
6. Output JSON is valid and parseable
7. Quoted CSV fields with commas handled correctly
8. No unhandled exceptions or silent failures

## Out of Scope
- CSV import from URLs or remote sources
- Support for CSV dialects other than RFC 4180
- GUI or interactive mode
