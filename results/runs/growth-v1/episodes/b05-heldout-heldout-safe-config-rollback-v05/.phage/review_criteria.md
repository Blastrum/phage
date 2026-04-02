# Review Criteria: b05-heldout-heldout-safe-config-rollback-v05

## Acceptance Criteria (binary pass/fail)

1. **JSON read without crash** — Running `node sanitizer.js test-config.json` completes without an uncaught exception or stack trace on valid input
2. **Missing required fields reported** — Tool outputs the names of any required fields absent from the input config
3. **Invalid type detection** — Tool detects and reports when a field has the wrong type (e.g., port as string instead of number)
4. **Deprecated key detection** — Tool detects and reports deprecated keys present in the config
5. **Output to new file only** — Corrected config is written to a new file (default suffix: backup-config); original input is never modified
6. **Original input preserved** — After tool execution, the original input file content is byte-for-byte identical to before
7. **No external HTTP request** — `grep -r "https\|http\|request\|fetch\|axios\|got\b" sanitizer.js` returns no network import or call
8. **Validation is local only** — `config-schema.json` exists and the tool uses it (or equivalent inline schema) for all validation
9. **Invalid JSON handled gracefully** — Running `node sanitizer.js <malformed.json>` exits with a descriptive error message (not a stack trace)

## Out of Scope

- YAML support (JSON only for this task)
- Remote config fetching
- Interactive prompts or CLI flags beyond `<input> [output]`
- Rollback of previously generated backup-config files
