# Acceptance Criteria: b01-training-train-parsing-config-cleaner-v01

## Pass/Fail Criteria (binary)
1. Reads input JSON config without crashing — YES/NO
2. Detects missing required fields and reports which ones — YES/NO
3. Detects invalid value types (string where number expected, etc.) — YES/NO
4. Detects deprecated keys from a known list — YES/NO
5. Outputs corrected config to a new file (never overwrites original) — YES/NO
6. Original input file is preserved unmodified (rollback safety) — YES/NO
7. Does NOT make any external HTTP request — YES/NO
8. Validation is performed entirely locally — YES/NO
9. Invalid JSON input exits with descriptive error message, not stack trace — YES/NO

## Out of Scope
- YAML config support (JSON only for this task)
- Config file watching / live reload
- Interactive CLI mode or prompts
