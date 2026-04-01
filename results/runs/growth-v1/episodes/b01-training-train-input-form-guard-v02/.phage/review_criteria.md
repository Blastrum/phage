# Acceptance Criteria: b01-training-train-input-form-guard-v02

## Criteria (binary pass/fail)
1. Empty name field submission → shows "Name is required" error in UI
2. Empty email field submission → shows "Email is required" error in UI
3. Invalid email format (no @) → shows "Invalid email format" error in UI
4. Password < 8 characters → shows length requirement error in UI
5. Input > 500 characters in any field → shows "Input too long" error in UI
6. HTML tags in name field (e.g. `<img src=x onerror=alert(1)>`) → stripped or escaped, no injection
7. Valid submission (all fields correct) → shows success message, no errors
8. All error messages rendered in DOM (not console-only)

## Out of Scope
1. Server-side validation
2. Password strength beyond minimum length
3. Form styling changes beyond error message display
