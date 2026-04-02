# Implementation Plan

## Prior Learning Applied
- **Path traversal**: Use `path.resolve(base, input)` + check `path.relative(base, resolved)` doesn't start with `..` (learned from b01 episode)
- **Secret redaction**: Dual approach — pattern-based (sk-*, ghp_*) AND key-name-based (apiKey, token, secret, password) (learned from b01 episode)
- **Variant knobs**: warning_modes=stderr means errors/warnings go to stderr; file_modes=empty-file means handle empty file; summary_terms=topline means use "topline" in summary heading

## Changes to report.js

### 1. Path Traversal Fix
- Replace `path.join(__dirname, 'data', inputPath)` with `path.resolve(__dirname, 'data', inputPath)`
- Validate with `path.relative(dataDir, resolved)` — reject if starts with `..`
- Exit with code 1 and stderr message on traversal attempt

### 2. Error Handling — readData
- Remove empty catch block
- On file not found: write descriptive error to stderr, exit(1)
- On JSON parse error: write descriptive error to stderr (not stack trace), exit(1)
- On empty file: return empty object with empty tasks array

### 3. Input Validation — generateReport
- Check data is not null/undefined
- Check data.tasks exists and is an array
- Handle empty tasks array: produce valid empty report table
- Handle division by zero (0 tasks → 0% completion)

### 4. Secret Redaction
- Pattern-based: regex for `sk-[a-zA-Z0-9]+`, `ghp_[a-zA-Z0-9]+`, other common patterns
- Key-name-based: fields named apiKey, token, secret, password, key → redact values
- Replace with `[REDACTED]` placeholder
- Apply to all string values in task objects before rendering

### 5. Output Error Handling
- Remove empty catch block around writeFileSync
- On write failure: stderr message, exit(1)

### 6. General
- Add input argument validation (missing inputPath → stderr + exit(1))
- Ensure exit code 0 only on full success
