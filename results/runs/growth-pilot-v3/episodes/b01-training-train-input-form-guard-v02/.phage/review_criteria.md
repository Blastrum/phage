# Acceptance Criteria: b01-training-train-input-form-guard-v02

1. Empty name submission shows "Name is required" error visible in the UI
2. Empty email submission shows "Email is required" error visible in the UI
3. Invalid email format (no @, no domain) shows "Invalid email format" error visible in the UI
4. Password < 8 characters shows length requirement error visible in the UI
5. Input > 500 characters in any field shows "Input too long" error visible in the UI
6. HTML tags in name field are stripped or escaped (no injection possible)
7. Valid submission (all fields correct) shows success message with no errors
8. All error messages are rendered in the DOM (not console.log only)

## Out of Scope
- Server-side validation
- Database storage or API calls
- Password strength beyond minimum length
- CSRF protection
