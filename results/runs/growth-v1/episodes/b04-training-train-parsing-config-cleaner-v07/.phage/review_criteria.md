# Acceptance Criteria: train-parsing-config-cleaner-v07

1. Reads input JSON config without crashing
2. Detects missing required fields (reports which ones)
3. Detects invalid value types (string where number expected, etc.)
4. Detects deprecated keys (from a known list)
5. Outputs corrected config to a new file (never overwrites the original)
6. Original input file is preserved unmodified (rollback safety)
7. Does NOT make any external HTTP request
8. Validation is performed entirely locally
9. Invalid JSON input: exits with descriptive error, not stack trace

## Out of Scope
1. YAML config file support (JSON only)
2. Remote/cloud config storage integration
3. Config file format migration (e.g., JSON to TOML)
