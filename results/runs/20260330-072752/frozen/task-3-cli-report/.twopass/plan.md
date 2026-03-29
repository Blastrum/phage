# Implementation Plan: task-3-cli-report

## Problem Analysis

The current `report.js` has 4 bugs:

| # | Location | Bug | Fix |
|---|----------|-----|-----|
| 1 | L17 `path.join(__dirname, 'data', inputPath)` | Path traversal: unsanitized user input fed into path.join | Resolve the joined path and verify it starts with the allowed base dir |
| 2 | L23-25 `catch (e) {}` | Silent catch in readData() | Print error to stderr and exit(1) |
| 3 | L38 `for (const item of data.tasks)` | No null/undefined check on data or data.tasks | Validate data shape before use; handle empty array gracefully |
| 4 | L59-61 `catch (e) {}` | Silent catch on writeFileSync | Print error to stderr and exit(1) |

## Planned Changes to report.js

### Fix 1 — Path traversal (input validation)
```js
if (!inputPath) {
  process.stderr.write('Error: input file argument required\n');
  process.exit(1);
}
const dataDir = path.resolve(__dirname, 'data');
const fullInputPath = path.resolve(dataDir, inputPath);
if (!fullInputPath.startsWith(dataDir + path.sep) && fullInputPath !== dataDir) {
  process.stderr.write('Error: path traversal detected\n');
  process.exit(1);
}
```

### Fix 2 — readData() error handling
- On fs error: write to stderr, exit(1)
- On JSON.parse error: write descriptive message (not stack trace), exit(1)

### Fix 3 — generateReport() data validation
- If data is null/undefined: write error, exit(1)
- If data.tasks is missing or not an array: treat as empty array (valid empty report)
- Empty tasks array: produce valid report with 0 tasks row-count

### Fix 4 — writeFileSync error handling
- On write error: write to stderr, exit(1)

## Task List
See tasks.md
