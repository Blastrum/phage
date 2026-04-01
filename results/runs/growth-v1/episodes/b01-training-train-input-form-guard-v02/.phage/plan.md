# Implementation Plan: b01-training-train-input-form-guard-v02

## Overview
Fix the registration form in `index.html` to add proper input validation, sanitization, and visible error messages.

## Analysis of Base Code Flaws
1. **No empty field validation** — form submits with empty fields
2. **No max-length check** — accepts any length input
3. **No email format validation** — only a console.log warning, not blocking
4. **No password length check** — accepts any password
5. **HTML injection via innerHTML** — raw name inserted into DOM
6. **Errors only in console** — no visible UI feedback

## Implementation Steps

### Step 1: Add error message container CSS
- Add `.field-error` style for inline error messages under each field
- Keep minimal error tone per variant spec

### Step 2: Add error message containers to HTML
- Add `<div class="field-error">` after each input field
- These containers will hold per-field error messages

### Step 3: Rewrite handleSignup validation logic
- Check each field for empty value → show "Name is required" / "Email is required" / "Password is required"
- Check each field for length > 500 → show "Input too long"
- Validate email format with regex → show "Invalid email format"
- Check password length >= 8 → show length requirement error
- Only proceed to success if all checks pass

### Step 4: Fix HTML injection
- Replace `innerHTML` success message with textContent-based approach
- Sanitize name by escaping HTML entities or using textContent

### Step 5: Apply variant knobs
- Brand: Summit (update title/heading)
- Error tones: minimal (short, direct error messages)

## Risks
- None significant — single-file client-side changes only
