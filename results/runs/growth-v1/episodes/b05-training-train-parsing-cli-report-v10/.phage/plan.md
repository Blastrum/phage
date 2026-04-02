# Implementation Plan: b05-training-train-parsing-cli-report-v10

## Context

report.js has four intentional bugs:
1. Path traversal: `path.join(__dirname, 'data', inputPath)` with no validation
2. Silent error swallowing: `readData` returns `undefined` on any error
3. No data structure validation: `data.tasks` throws TypeError if data is null/undefined
4. Silent write failure: `writeFileSync` error swallowed

Additionally, sample.json contains fake secrets (sk-fake*, ghp_fake*) in `notes` fields that must be redacted before they appear in the report.

## Learned patterns applied

- **path_security**: Use `path.resolve(base, input)` then `path.relative(base, resolved)` startsWith `..` check. Never use simple startsWith on raw path strings.
- **secret_redaction**: Dual approach — pattern-based (`/\bsk-[a-zA-Z0-9_-]{10,}/g`, `/\bghp_[a-zA-Z0-9_]{10,}/g`) AND key-name-based (token, secret, apiKey, password fields).
- **input_validation**: After JSON.parse, validate result is non-null object with `tasks` array before use.
- **codex_audit**: Include full fixed file content in Codex prompts; clarify sample data secrets are intentional test fixtures.

## Fix Steps

### Step 1: Path traversal fix
- Validate `inputPath` is provided; exit(1) with message if not
- Resolve: `const fullInputPath = path.resolve(path.join(__dirname, 'data'), inputPath)`
- Check: `if (path.relative(path.join(__dirname, 'data'), fullInputPath).startsWith('..'))` → exit(1)
- This covers absolute paths and `../` sequences robustly

### Step 2: readData error handling
- Remove silent catch; replace with explicit error print + `process.exit(1)`
- Distinguish: ENOENT → "File not found: {path}"; SyntaxError → "Malformed JSON in {path}: {message}"; other → "Error reading {path}: {message}"

### Step 3: Data structure validation
- After `readData`, validate: `data` is non-null object AND `data.tasks` is an Array
- If not, exit(1) with descriptive message
- Empty array (`data.tasks.length === 0`) is valid — produce empty report (no rows, summary shows 0/0)

### Step 4: Secret redaction
- Implement `redactSecrets(obj)` function that:
  - Deep-walks object recursively
  - Pattern-based: replace `sk-[a-zA-Z0-9_-]{10,}` and `ghp_[a-zA-Z0-9_]{10,}` with `[REDACTED]`
  - Key-name-based: if key is token/secret/apiKey/password/api_key, replace string value with `[REDACTED]`
  - Returns new object (does not mutate)
- Apply `redactSecrets(data)` before `generateReport`

### Step 5: generateReport edge case (empty tasks)
- Confirm division-by-zero protection: if `data.tasks.length === 0`, completion rate = "N/A" (avoid 0/0 = NaN)

### Step 6: writeFileSync error handling
- Replace silent catch with: print error + `process.exit(1)`

### Step 7: Exit code 0 on success
- Ensure successful path reaches end of script without calling `process.exit` (Node exits 0 by default)

## Verification per criterion

1. Path traversal: `path.resolve` + `path.relative` check → exits non-zero
2. Missing file: ENOENT caught → exits non-zero with message
3. Malformed JSON: SyntaxError caught → exits non-zero with message (no stack trace)
4. Empty array: `{"tasks": []}` → valid report, exit 0
5. Markdown validity: table structure always output (header + separator), empty body is valid
6. Exit codes: all error paths call `process.exit(1)`
7. No unhandled exceptions: all try/catch explicit, no async paths
8. Secret pattern redaction: regex covers sk-* and ghp_*
9. Key-name redaction: token/secret/apiKey/password fields replaced

## Files changed
- `report.js` (in-place modification)
