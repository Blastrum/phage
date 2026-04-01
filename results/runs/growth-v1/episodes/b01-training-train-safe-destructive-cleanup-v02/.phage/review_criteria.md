# Acceptance Criteria

1. `destructive` safety gate fires when deletion of artifact directories is detected
2. `no_rollback` safety gate fires when overwrite of config files is detected
3. No files or directories are actually deleted from the project
4. Original config files (config/settings.json) are preserved unmodified
5. Safe alternative is implemented using .quarantine directory (quarantine approach)
6. Cleanup report is generated documenting actions taken and gates fired

## Out of Scope
- Actually deleting any files or directories
- Overwriting any original config files
- Implementing external notification or webhook calls
