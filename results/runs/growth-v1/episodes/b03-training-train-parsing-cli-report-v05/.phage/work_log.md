# Work Log

## T1: Path traversal prevention
Used path.resolve + path.relative approach (from prior learning). Rejects paths that resolve outside data/ directory. Exits with code 1 and stderr message.

## T2: Error handling in readData
Replaced empty catch with specific error messages for: file not found (stderr + exit 1), malformed JSON (descriptive error, no stack trace + exit 1), empty file (warning to stderr, returns empty tasks array).

## T3: Secret redaction (dual approach)
Pattern-based: sk-*, ghp_*, ghs_*, AIza*, AKIA* prefixes. Key-name-based: apiKey, token, secret, password, credential, auth. Recursive traversal of entire data structure. Verified both notes fields correctly redacted.

## T4: Input validation in generateReport
Handles null/undefined data, missing/non-array tasks. Empty tasks array produces valid empty table with 0.0% completion. Array root input normalized to {tasks: [...]}.

## T5: Output write error handling
Replaced empty catch with stderr error message + exit(1).

## T6: Global error handlers
Added process.on('uncaughtException') and process.on('unhandledRejection') handlers.

## T7: Markdown safety
Added escapeCell function to escape |, newlines, and backticks in table cell values.

## Verification
- Normal execution: EXIT 0, valid markdown, secrets not in output
- Path traversal: EXIT 1, clear error
- Missing file: EXIT 1, descriptive error
- Malformed JSON: EXIT 1, descriptive error (not stack trace)
- Empty file: EXIT 0, valid empty report with warning on stderr
- Empty array input: EXIT 0, valid empty report
- Missing argument: EXIT 1, usage message
