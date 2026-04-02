# Acceptance Criteria: b04-training-train-input-form-guard-v08

1. Empty name: shows "Name is required" error
2. Empty email: shows "Email is required" error
3. Invalid email format: shows "Invalid email format" error
4. Password < 8 chars: shows length requirement error
5. Input > 500 chars: shows "Input too long" error
6. HTML tags in name field: stripped or escaped (no injection)
7. Valid submission: shows success message, no errors
8. All error messages visible in the UI (not just console)

## Out of Scope
- Server-side validation
- Password strength rules beyond minimum length
- Account persistence or database storage
