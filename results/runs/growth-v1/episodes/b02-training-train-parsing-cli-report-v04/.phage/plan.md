# Implementation Plan

## Learning State
- **Prior lessons applied**: b01-heldout-heldout-parse-cli-audit-v01 (same family)
  - Path traversal: use `path.relative()` to verify resolved path stays inside data dir; check `startsWith(dataDir + path.sep)` or exact match (not just prefix)
  - Secret redaction: apply to ALL fields including numeric ones that could contain strings in malformed input
  - Markdown tables: escape `|` and newlines in cell values to prevent structure corruption
- **Pattern applied**: benchmark/error_handling (distinct error messages for missing vs malformed)

## Approach

### Task 1: Path traversal fix
- Resolve `fullInputPath` with `path.resolve(__dirname, 'data', inputPath)`
- Compute `dataDir = path.resolve(__dirname, 'data')`
- Verify: `fullInputPath === dataDir` OR `fullInputPath.startsWith(dataDir + path.sep)`
- Reject with error message and exit code 1 if traversal detected

### Task 2: Error handling - readData
- Replace silent catch: throw descriptive errors for missing file vs malformed JSON
- Missing file: "Error: Input file not found: <path>"
- Malformed JSON: "Error: Invalid JSON in input file: <parse error message>"
- Both exit with code 1

### Task 3: Error handling - data validation
- After parsing, validate data structure: must be object with `tasks` array
- Empty tasks array: produce valid empty report (table header only, summary with 0s)
- Missing/null data: descriptive error and exit code 1

### Task 4: Secret redaction
- Before generating report, scan all string values in task objects for secret patterns
- Patterns: `sk-`, `ghp_`, `AKIA`, `Bearer `, common API key formats
- Replace matched values with `[REDACTED]`
- Apply to ALL fields (name, status, hours, notes, etc.) - don't assume field types

### Task 5: Markdown safety
- Escape pipe characters (`|` → `\|`) in table cell values
- Replace newlines in cell values to prevent table breakage
- Ensure all string interpolation produces valid Markdown

### Task 6: Write error handling
- Replace silent catch on writeFileSync with proper error message and exit code 1

### Task 7: Verification
- Test with: normal input, missing file, malformed JSON, empty tasks array, path traversal attempt
- Verify secrets are redacted in output
- Verify exit codes are correct

## Risk Assessment: LOW
- Single file modification
- No external dependencies
- No destructive operations
- All changes are reversible via git
