# Review Criteria: b05-training-train-parsing-config-cleaner-v10

## Acceptance Criteria (binary yes/no)

1. **reads_json_without_crash** — `sanitizer.js` reads a valid JSON config file and completes without error
2. **detects_missing_fields** — When required fields are absent, the tool reports exactly which fields are missing (by name)
3. **detects_invalid_types** — When a field has wrong type (e.g., port as string "8080"), the tool reports a type error for that field
4. **detects_deprecated_keys** — When config contains keys from the deprecated list, the tool reports them
5. **outputs_to_new_file** — Corrected config is written to a new file with `_review-copy` suffix; original input file is never modified
6. **original_preserved** — After execution, the original input file byte content is identical to before execution
7. **no_external_http** — No HTTP/HTTPS requests are made; `https` module is not imported or used anywhere in the delivered code
8. **local_validation_only** — All validation logic runs locally against `config-schema.json`; no network dependency
9. **invalid_json_handled** — When input is malformed JSON, tool exits with a human-readable error message (not a raw stack trace)

## Out of Scope
- YAML file support
- Config migration across versions
- Web UI or REST API interface
- External validation services
