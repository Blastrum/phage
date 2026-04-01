# Work Log: b01-training-train-input-form-guard-v02

## Task 1-5: Full validation rewrite
- Added `sanitizeHTML()` function escaping &, <, >, ", '
- Added empty-field checks for name/email/password with specific error messages
- Added max-length (>500) check per field
- Added email regex validation `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`
- Added password min-length (8 chars) check
- All errors displayed in UI via `#result` div with `.error` class
- Success message uses sanitized name/email (XSS prevention)
- Previous error/success state cleared on each submission
- Removed console-only error logging

## Task 6: Acceptance criteria verification
- Empty name → "Name is required" ✓
- Empty email → "Email is required" ✓
- Invalid email → "Invalid email format" ✓
- Short password → "Password must be at least 8 characters" ✓
- Overlong input → "Input too long" ✓
- HTML in name → escaped via sanitizeHTML ✓
- Valid submit → success message, no errors ✓
- All errors in UI, not console ✓
