# Work Log: b05-training-train-parsing-cli-report-v10

## Task T1: redactSecrets function
Added dual-approach secret redaction: pattern-based (sk-*, ghp_* regex) + key-name-based (token/secret/apiKey/password). Deep-walks object recursively, returns new object. Applied before generateReport.

## Task T2: Path traversal fix
Used path.resolve(DATA_DIR, inputArg) + path.relative check. Rejects if relative path starts with '..' or is absolute. Exits 1 with clear message.

## Task T3: readData error handling
Removed silent catch. ENOENT -> "File not found" + exit 1. SyntaxError -> "Malformed JSON" + exit 1. Other -> generic message + exit 1.

## Task T4: Data structure validation
Added null/object/array checks after readData. Validates tasks is an Array. Exit 1 with descriptive message.

## Task T5: Empty tasks edge case
Added total === 0 branch: shows "Completion rate: N/A" instead of NaN.

## Task T6: writeFileSync error handling
Replaced silent catch with print + exit 1.

## Task T7: Secret redaction applied
redactSecrets(rawData) called before generateReport.

## Task T8: cell() escaping (Phase 4 rework)
Added cell() helper that escapes | -> \| and strips newlines from table cell values. Fixes Markdown validity for arbitrary input data.
