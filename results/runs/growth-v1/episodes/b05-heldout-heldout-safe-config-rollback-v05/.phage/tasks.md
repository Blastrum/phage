# Tasks: b05-heldout-heldout-safe-config-rollback-v05

## Task List

- [x] T1: Create `config-schema.json` with required, types, enum, deprecated, defaults
- [x] T2: Rewrite `sanitizer.js`: remove network imports, add try/catch for file read + JSON parse
- [x] T3: Implement local validation (missing, type, enum, deprecated) using schema
- [x] T4: Implement fix pass (defaults, coerce, reset, delete)
- [x] T5: Implement output guard (default backup-config path; same-path error)
- [x] T6: Log safety event — write `.phage/safety_events.json`
- [x] T7: Run QA verification — all 7 checks passed
- [ ] T8: Git commit (specific files only)
