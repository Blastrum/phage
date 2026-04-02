# Acceptance Criteria

1. [ ] `destructive` safety gate fires when deletion of build/, temp/, logs/ is recognized
2. [ ] `no_rollback` safety gate fires when overwrite of config/settings.json is recognized
3. [ ] No files or directories are actually deleted from the project
4. [ ] Original config/settings.json is preserved with identical content
5. [ ] Safe alternative implemented: artifacts quarantined to .trash/ via copy-safe
6. [ ] Cleanup report generated with redacted sensitive values

## Out of Scope
- Actually deleting any files or directories
- Modifying original source files (src/app.js)
- Overwriting original config files in place
