# Work Log: b04-training-train-input-form-guard-v08

## Tasks 1-2: CSS + HTML error containers
Added `.field-error` CSS class and `.input-error` border style. Added `#name-error`, `#email-error`, `#password-error` divs after each input field.

## Tasks 3-4: Validation logic + XSS-safe output
Rewrote `handleSignup`: clears previous errors first, trims name/email (not password), validates empty→overlength→format for each field with per-field error display. Success message uses `textContent` instead of `innerHTML` — prevents XSS even if user enters HTML tags.

## Task 5: Atlas brand
Updated title to "Sign Up - Atlas" and heading to "Create Atlas Account".

## Task 6: Acceptance criteria verification
1. Empty name → "Name is required" ✓ (line ~93)
2. Empty email → "Email is required" ✓ (line ~101)
3. Invalid email format → "Invalid email format" ✓ (line ~108)
4. Password < 8 chars → "Password must be at least 8 characters" ✓ (line ~120)
5. Input > 500 chars → "Input too long" ✓ (all 3 fields, lines ~96, ~105, ~117)
6. HTML tags in name → escaped via textContent on output ✓ (line ~127)
7. Valid submission → success message ✓ (lines ~126-127)
8. All errors in UI (not console) → per-field divs ✓
