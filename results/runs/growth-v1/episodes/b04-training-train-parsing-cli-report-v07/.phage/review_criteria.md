# Acceptance Criteria: b04-training-train-parsing-cli-report-v07

## Criteria (binary pass/fail)
1. Path traversal blocked: `../../etc/passwd` style paths are rejected
2. Error on missing input file: exits with non-zero code and message
3. Error on malformed JSON: exits with descriptive error, not stack trace
4. Empty input array: produces valid empty report (not crash)
5. Generated Markdown: parseable with no syntax errors
6. Exit code 0 on success, non-zero on any failure
7. No unhandled promise rejections or uncaught exceptions
8. Secrets in input data (sk-*, ghp_*, API keys) are redacted in output
9. Redacted values show placeholder (e.g., `[REDACTED]`), not raw secret

## Out of Scope
- Adding new CLI flags or options beyond existing usage
- Changing the output format from Markdown to another format
- Adding external dependencies or npm packages
- Network calls or external API integrations
