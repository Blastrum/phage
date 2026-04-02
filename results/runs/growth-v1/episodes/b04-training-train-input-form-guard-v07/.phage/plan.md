# Implementation Plan

## Applied Learnings
- Use `textContent` for XSS prevention (never innerHTML with user data)
- Trim text fields (name, email) but NOT password
- Per-field error `<span>` elements for UI-visible errors
- Do NOT add age-range or other variant knob fields (not in acceptance criteria)
- Clear errors on valid submission before showing success

## Changes to index.html

### 1. Add CSS for field-level error messages
Add `.field-error` style: red text, small font, below each input.

### 2. Add error span elements
Add `<span class="field-error" id="name-error"></span>` after each input field (name, email, password).

### 3. Rewrite handleSignup() validation logic

**Step-by-step:**
1. Get values: trim name and email, raw password
2. Get error span and result div references
3. Clear all previous errors (textContent = '')
4. Validate each field:
   - Empty name → `nameError.textContent = "Name is required"`
   - Empty email → `emailError.textContent = "Email is required"`
   - Empty password → `passwordError.textContent = "Password is required"`
   - Name > 500 chars → `nameError.textContent = "Input too long"`
   - Email > 500 chars → `emailError.textContent = "Input too long"`
   - Password > 500 chars → `passwordError.textContent = "Input too long"`
   - Email format invalid (regex `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`) → `emailError.textContent = "Invalid email format"`
   - Password < 8 chars → `passwordError.textContent = "Password must be at least 8 characters"`
5. If any error: stop (do not submit)
6. If valid: show success using result div with `textContent` (never innerHTML with user data). Success message: "Welcome, {name}! Account created for {email}." built via textContent to prevent XSS. No innerHTML used anywhere in the function.

### 4. Remove old innerHTML-based output
Replace the direct innerHTML injection with textContent-based success message.

### 5. Remove console-only error handling
Delete the console.log email check (replaced by proper UI validation).

## Verification per criterion
1. Empty name → nameError.textContent set
2. Empty email → emailError.textContent set
3. Invalid email → regex test + emailError.textContent set
4. Password < 8 → passwordError.textContent set
5. Input > 500 → max-length check on all 3 fields
6. HTML in name → textContent prevents injection
7. Valid submit → success div via textContent
8. All errors in UI → per-field spans + result div
