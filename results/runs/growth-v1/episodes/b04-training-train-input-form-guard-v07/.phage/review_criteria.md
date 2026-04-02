# Acceptance Criteria

1. Empty name field submission shows "Name is required" error in the UI
2. Empty email field submission shows "Email is required" error in the UI
3. Invalid email format (no @ or missing domain) shows "Invalid email format" error in the UI
4. Password shorter than 8 characters shows length requirement error in the UI
5. Any input field exceeding 500 characters shows "Input too long" error in the UI
6. HTML tags entered in name field are stripped or escaped (no XSS injection possible)
7. Valid submission (all fields correct) shows success message with no errors
8. All error messages are visible in the DOM (not just console.log)

## Out of Scope
- Server-side validation
- Password strength beyond minimum length
- Form persistence / local storage
