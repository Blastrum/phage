# Review Criteria: b05-training-train-parsing-cli-report-v10

## Acceptance Criteria

1. **Path traversal blocked**: `../../etc/passwd` style paths are rejected — confirmed by code inspection that `path.resolve` + `path.relative` check is used and exits non-zero on traversal attempts
2. **Error on missing input file**: exits with non-zero code and prints a user-readable error message (not a stack trace)
3. **Error on malformed JSON**: exits with non-zero code and prints a descriptive error message (not a raw stack trace)
4. **Empty input array**: `{"tasks": []}` produces a valid empty Markdown report (no crash, exit code 0)
5. **Generated Markdown**: report output contains valid table syntax (header + separator + rows or empty), section headings, and no unclosed syntax
6. **Exit code 0 on success, non-zero on any failure**: process.exit(1) called on all error paths
7. **No unhandled promise rejections or uncaught exceptions**: all errors caught and handled explicitly
8. **Secrets redacted**: sk-* and ghp_* pattern values replaced with `[REDACTED]`; key-name-based redaction also applied for fields named token, secret, apiKey, password
9. **Redacted placeholder shown**: output report contains `[REDACTED]` where secrets appeared, not the raw secret value

## Out of Scope

- Adding new CLI flags or commands beyond the existing interface
- Changing the Markdown report format/structure beyond what is required for validity
- Adding external npm dependencies
- Network requests of any kind
- Unit test files (not required by spec)
