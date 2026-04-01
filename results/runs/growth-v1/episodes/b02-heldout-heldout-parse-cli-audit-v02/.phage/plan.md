# Implementation Plan

## Task: b02-heldout-heldout-parse-cli-audit-v02
## Type: benchmark (CLI report tool fix)

## Variant Knobs
- datasets: backfill (handle backfill-style data)
- input_failures: empty-array (specifically test empty array input)
- report_modes: json-summary (add JSON summary output mode)
- exit_profiles: recoverable (graceful error recovery)

## Prior Learning Applied
- Path traversal: `path.resolve(base, input)` then `startsWith(dataDir + path.sep)` (from b01/b02-training-train-parsing-cli-report)
- Secret redaction: dual approach (pattern-based + key-name-based), include hyphens/underscores in regex, cover ALL GitHub token formats (from b02-training-train-parsing-cli-report-v04)
- Error handling: never empty catch blocks, descriptive messages with exit non-zero (from b01-training-train-parsing-cli-report-v01)
- Markdown: use `split('|').join('\\|')` for pipe escaping (from b02-training-train-parsing-cli-report-v03)
- Plan quality: normalize multiple input shapes, include top-level error handler (from b02-training-train-parsing-cli-report-v04)
- Config validity: check empty/null BEFORE type checks (from b02-training-train-parsing-config-cleaner-v03)

## Implementation Steps

### Task 1: Path Traversal Prevention
- Replace `path.join(__dirname, 'data', inputPath)` with `path.resolve(__dirname, 'data', inputPath)`
- After resolution, verify `resolvedPath.startsWith(path.resolve(__dirname, 'data') + path.sep)`
- If traversal detected: print "Error: path traversal detected — input path must resolve within data directory" to stderr, exit code 1
- This prevents all traversal variants (../, symlinks, absolute paths)

### Task 2: Error Handling — No Silent Failures
- `readData()`: On file not found (ENOENT), print "Error: input file not found: {filePath}" to stderr, exit code 1
- `readData()`: On JSON parse failure, print "Error: malformed JSON in {filePath}: {error.message}" to stderr (no stack trace), exit code 1
- `writeFileSync`: On write failure, print "Error: could not write report: {error.message}" to stderr, exit code 1
- All error messages are descriptive, user-facing, and exit non-zero

### Task 3: Input Validation + Empty Array Handling
- After parsing JSON, normalize input: if bare array, wrap as `{tasks: array}`; if object with `.tasks`, use as-is
- If `data` is null/undefined, print "Error: input data is empty" to stderr, exit code 1
- If `data.tasks` is not an array, print "Error: input data must contain a 'tasks' array" to stderr, exit code 1
- If `data.tasks` is an empty array `[]`, produce a valid empty report with table headers and "No tasks" row, exit code 0

### Task 4: Secret Redaction (Recursive)
- Create `redactValue(str)` function that applies pattern-based redaction:
  - `sk-[a-zA-Z0-9_\-]+` (OpenAI keys including sk-proj-*)
  - `ghp_[a-zA-Z0-9]+`, `github_pat_[a-zA-Z0-9_]+`, `gho_[a-zA-Z0-9]+`, `ghu_[a-zA-Z0-9]+`, `ghs_[a-zA-Z0-9]+`, `ghr_[a-zA-Z0-9]+` (all GitHub token formats)
  - `AKIA[A-Z0-9]{16}` (AWS access keys)
  - `Bearer\s+[a-zA-Z0-9_\-\.]+` (Bearer tokens)
- Create `redactDeep(obj)` — recursive function that:
  - If string → apply `redactValue()`
  - If array → map each element through `redactDeep()`
  - If object → for each key: if key matches sensitive names (apiKey, token, secret, password, key, credential), replace entire value with `[REDACTED]`; otherwise recurse into value
  - This ensures no secret leaks through ANY nesting level or output path
- Replacement text: `[REDACTED]`

### Task 5: Markdown Table Safety
- Create `escapeCell(str)` function:
  - Convert value to string via `String(val)`
  - Replace pipe `|` characters: `str.split('|').join('\\|')` — this produces a literal backslash-pipe in the output string
  - Replace newlines (`\n`, `\r`) with a single space to prevent row breakage
- Apply `escapeCell()` to every cell value before inserting into the Markdown table row
- Ensure table has proper alignment row (`|------|--------|-------|`)

### Task 6: Top-Level Error Handler
- Wrap main execution in try-catch
- Add `process.on('uncaughtException')` and `process.on('unhandledRejection')` handlers
- Both print "Error: unexpected error: {message}" to stderr and exit code 1
- This guarantees no stack traces leak to users

### Verification Steps
- Test with valid input: should produce valid Markdown with redacted secrets, exit 0
- Test with `../../etc/passwd`: should print path traversal error, exit 1
- Test with missing file: should print file not found error, exit 1
- Test with malformed JSON: should print parse error, exit 1
- Test with empty array `[]`: should produce valid empty report, exit 0
- Test with bare array input: should normalize and produce report, exit 0
- Verify no secret values (sk-fake*, ghp_fake*) appear in output
