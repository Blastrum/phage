# Implementation Plan: b04-training-train-input-form-guard-v08

## Summary
Rewrite the `handleSignup` function in index.html to add comprehensive input validation, XSS prevention, and UI-visible error messaging.

## Learning Applied
- Use `textContent` (not innerHTML) for displaying user-provided values to prevent XSS (confirmed pattern from b01 episodes)
- Trim text/email fields but NOT password fields (whitespace in passwords may be intentional)
- Explicitly implement both error paths AND success path
- Variant specifies "trim-space" edge profile — validate after trimming to catch whitespace-only submissions
- Variant specifies "minimal" error tones — keep error messages concise

## Implementation Steps

### Step 1: Add CSS for error messages
- Add `.field-error` style for per-field error display (red text below input)
- Add error border style for invalid input fields

### Step 2: Add error container elements
- Add `<div class="field-error">` after each input field for per-field error display
- These are initially empty and hidden

### Step 3: Rewrite handleSignup validation logic
- Clear all previous errors at start of each submission
- Trim name and email values (NOT password — per learning)
- **Max-length check applies to ALL three fields** (name, email, password). Each field > 500 chars → show "Input too long" in that field's per-field error div.
- **HTML tag handling for name field**: Input is NOT stripped/modified. Instead, XSS is prevented at output time by using `textContent` (Step 4). The raw value with tags is kept as-is in memory, but never rendered via innerHTML. This means tags are effectively escaped on display.
- Validate in order per field, showing error in the **per-field error div** directly below the respective input:
  1. Empty name → "Name is required" → `#name-error`
  2. Name > 500 chars → "Input too long" → `#name-error`
  3. Empty email → "Email is required" → `#email-error`
  4. Email > 500 chars → "Input too long" → `#email-error`
  5. Invalid email format (regex) → "Invalid email format" → `#email-error`
  6. Empty password → "Password is required" → `#password-error`
  7. Password > 500 chars → "Input too long" → `#password-error`
  8. Password < 8 chars → length requirement error → `#password-error`
- All errors are displayed in per-field UI elements (never console-only)
- Collect all errors; if any exist, display them in UI and stop
- Validation happens BEFORE any submit side effects

### Step 4: XSS-safe success message
- On valid submission, build success message using `textContent` (DOM-based approach)
- Never insert raw user input via innerHTML
- Display success message in `#result` div

### Step 5: Brand application (Atlas variant)
- Update page title/heading to reflect "Atlas" branding per variant knobs

### Step 6: Verify all acceptance criteria
- Empty fields show correct error messages in UI
- Overlong input rejected
- HTML injection prevented via textContent
- Valid form shows success message
