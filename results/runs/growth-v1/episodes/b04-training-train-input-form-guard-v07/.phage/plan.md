# Implementation Plan: b04-training-train-input-form-guard-v07

## Overview
Fix all 5 intentional flaws in the registration form's client-side validation by adding proper input guards, sanitization, and UI-visible error feedback.

## Shared Learnings Applied
- **XSS prevention**: Use `textContent` instead of `innerHTML` for all user-data DOM output (from b01-v02, b03-v05, b04-v07 pattern)
- **Plan completeness**: Include explicit verification step per acceptance criterion (from b03-v05)

## Implementation Steps

### Step 1: Add CSS for error messages
Add `.field-error` style class to display inline error messages below each input field. Errors styled distinctly (red text) and visible in the DOM.

### Step 2: Add error container elements
Add a `<span class="field-error">` element after each input field (name, email, password) to hold per-field error messages.

### Step 3: Rewrite handleSignup() with full validation
Replace the existing buggy function with:
1. **Clear previous errors** at start of each submission attempt
2. **Empty field checks**: If name/email/password is empty (after trim), show "[Field] is required" in the corresponding error span
3. **Max-length checks**: If any field value.length > 500, show "Input too long" error
4. **Email format validation**: Use regex to validate email format. Show "Invalid email format" if fails
5. **Password length check**: If password.length < 8, show length requirement error
6. **Collect errors**: If any errors exist, stop submission (no success message)
7. **Success path**: Use `textContent` (NOT innerHTML) to display success message. Create elements via DOM API to avoid any injection vector
8. **Remove console-only error**: Delete the console.log email check that never shows in UI

### Step 4: Input sanitization for HTML injection
Since we use `textContent` exclusively for output, HTML tags in name field are automatically neutralized — they render as literal text, not parsed HTML. No separate sanitization step needed; the DOM API handles it.

## Verification Steps (1:1 with acceptance criteria)
1. Submit with empty name → "Name is required" visible in UI
2. Submit with empty email → "Email is required" visible in UI
3. Submit with invalid email (e.g., "notanemail") → "Invalid email format" visible in UI
4. Submit with password < 8 chars → length error visible in UI
5. Submit with >500 char input → "Input too long" visible in UI
6. Submit with `<img src=x onerror=alert(1)>` as name → no script execution, text rendered literally
7. Submit with valid data → success message, no error messages
8. All errors rendered in DOM elements (not console)

## Risk Assessment
- **Low risk**: Single-file client-side change, no external dependencies
- **Rollback**: Copy base/index.html back
