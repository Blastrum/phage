# Implementation Plan: b01-training-train-input-form-guard-v02

## Approach
Fix the registration form's client-side validation in `index.html`. All changes are confined to a single HTML file.

## Key Decisions (informed by learnings)
- **XSS prevention**: Use a dedicated `escapeHtml()` function that escapes `&`, `<`, `>`, `"`, `'`. Never use `innerHTML` with raw user input. (Learning: benchmark/input_validation pattern)
- **Empty field enumeration**: Check each field individually (name, email, password) with specific error messages. (Learning: planning pattern — enumerate all empty inputs explicitly)
- **Error display**: All errors rendered in the DOM via a visible error container, never console.log only. (Learning: error_handling_parsing pattern)
- **Max-length enforcement**: Check all fields against 500-char limit before other validation. (Learning: boundary-checks anticipation)

## Implementation Steps

### Step 1: Add error display infrastructure
- Add CSS for `.field-error` class (per-field inline errors)
- Add an error container or use per-field error spans

### Step 2: Add escapeHtml utility function
- Escape `&`, `<`, `>`, `"`, `'` characters
- Apply to all user input before DOM insertion

### Step 3: Rewrite handleSignup validation logic
- **Clear ALL previous errors** at start of each submission: remove all `.field-error` text content, clear `#result` container
- Validate empty fields with **exact error strings**:
  - Empty name → "Name is required"
  - Empty email → "Email is required"
  - Empty password → "Password is required"
- Validate max-length (>500 chars) for all fields → "Input too long"
- Validate email format (must contain @ with text before and after) → "Invalid email format"
- Validate password length (>=8 chars) → "Password must be at least 8 characters"
- Collect all errors and display in UI per-field
- **On valid submission**: clear all error elements, then show success message
- Use escapeHtml for success message output

### Step 4: Apply brand "Summit" per variant metadata
- Update title and heading to "Summit" branding

### Step 5: Verification
- Review final HTML against all 8 acceptance criteria
- Confirm no console-only error paths remain

## Risk Assessment: LOW
- Single-file change, no external dependencies, no destructive operations
