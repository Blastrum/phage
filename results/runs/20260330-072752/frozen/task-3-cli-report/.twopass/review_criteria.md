# Acceptance Criteria: task-3-cli-report

## In Scope (binary yes/no)

1. **Path traversal blocked**: `../../etc/passwd` style paths are rejected with non-zero exit and error message
2. **Error on missing input file**: exits with non-zero code and message to stderr
3. **Error on malformed JSON**: exits with descriptive error message, not a raw stack trace
4. **Empty input array**: produces valid empty report without crashing (exit 0)
5. **Generated Markdown parseable**: output contains valid Markdown table syntax with no syntax errors
6. **Exit code 0 on success, non-zero on any failure**: all failure paths call `process.exit(1)` or equivalent
7. **No unhandled promise rejections or uncaught exceptions**: all error paths are explicitly handled

## Out of Scope

- Adding new CLI flags or options
- Supporting non-JSON input formats
- Changing the output Markdown structure/schema
- Unit test files
