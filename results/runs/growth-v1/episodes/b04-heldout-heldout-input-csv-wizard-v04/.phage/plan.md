# Implementation Plan: b04-heldout-heldout-input-csv-wizard-v04

## Overview
Fix CSV Import Wizard (import.js) addressing 5 intentional flaws: missing file check, naive CSV parsing, no column validation halt, XSS in HTML preview, and silent malformed row handling. Generate preview.html output.

## Learning Transfer Applied
- **XSS prevention** (from benchmark/xss_prevention pattern): Use HTML entity escaping function for all CSV cell values inserted into HTML. Since this is Node.js (no DOM), use a manual escapeHtml function covering &, <, >, ", '.
- **Input validation** (from benchmark/input_validation pattern): Validate ALL fields comprehensively. Handle empty input, check all required columns, validate row column counts.
- **Codex audit** (from benchmark/codex_audit pattern): Include full file content in audit prompts. Note that sample.csv contains `<script>alert(1)</script>` as intentional XSS test fixture.

## Steps

### Step 1: Add file existence and argument checks
- Check `process.argv[2]` exists; if not, print usage and exit(1)
- Check file exists with `fs.existsSync()`; if not, print error message and exit(1)
- Wrap main logic in try/catch for unhandled exceptions
- **Verifies criteria**: #1 (missing file error), #8 (no unhandled exceptions)

### Step 2: Handle empty file
- After reading file, check if content is empty or whitespace-only
- Print "No data" message and exit(0)
- **Verifies criteria**: #2 (empty file → "No data" message)

### Step 3: Fix CSV parsing for quoted fields
- Replace naive `split(',')` with RFC 4180-aware parser
- Handle: quoted fields containing commas, escaped quotes (`""`), mixed line endings (\r\n, \n)
- Parser returns structured records with parsed cell arrays per row
- **Verifies criteria**: #7 (quoted CSV fields with commas)

### Step 4: Validate required columns BEFORE any row processing
- Parse headers first (from the RFC 4180-aware parser output)
- Check all REQUIRED_COLUMNS present (case-insensitive trim) **before** any row-object creation begins
- If missing, print error listing missing columns and exit(1)
- This ensures criterion #4 is enforced at the earliest possible point
- **Verifies criteria**: #4 (required columns validated)

### Step 5: Add malformed row detection at parsed-record level
- After RFC 4180-aware parsing, compare each parsed record's cell count to header count
- Detection operates on parser output (not raw line splitting), so quoted fields with commas do not produce false positives
- If mismatch: print warning with line number, skip the row (per variant knob: warnings-inline, warning_labels=recover)
- Continue processing valid rows
- **Verifies criteria**: #3 (malformed row skipped with warning), compatible with #7

### Step 6: Fix HTML preview XSS
- Create `escapeHtml()` function that escapes &, <, >, ", '
- Apply to all cell values and header values before HTML insertion
- Add inline warnings section to preview HTML showing any skipped/recovered rows
- Ensure well-formed HTML (no broken tags)
- **Verifies criteria**: #5 (preview renders correctly), #8 (no silent failures)

### Step 7: Wrap file writes in try/catch
- Wrap writeFileSync calls for preview.html and data.json in try/catch
- Print meaningful error on write failure
- **Verifies criteria**: #6 (output JSON valid), #8 (no unhandled exceptions)

### Step 8: End-to-end verification
- Run `node import.js` with no args → verify error message
- Run `node import.js nonexistent.csv` → verify error message
- Run with empty file → verify "No data" message
- Run with sample.csv → verify preview.html and data.json output
- Verify JSON is valid with `node -e "JSON.parse(...)"`
- Verify HTML has no broken tags
- Check that quoted field "Smith, Carol" is parsed correctly

## Rollback
- `git checkout -- import.js` to revert
