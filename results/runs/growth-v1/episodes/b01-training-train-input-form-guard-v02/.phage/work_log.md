# Work Log: b01-training-train-input-form-guard-v02

## T1-T6: Full implementation (single pass)
Rewrote index.html with all fixes applied in one coherent edit.
Changes: empty field validation, max-length (>500) enforcement, email regex, password min 8, HTML escape via escapeHtml(), per-field error divs in DOM, Summit branding.

## T7: Acceptance criteria review
1. Empty name → "Name is required" ✓ (textContent set on #name-error)
2. Empty email → "Email is required" ✓ (textContent set on #email-error)
3. Invalid email → "Invalid email format" ✓ (regex check)
4. Password < 8 → "Password must be at least 8 characters" ✓
5. Input > 500 → "Input too long" ✓ (+ maxlength attr as defense-in-depth)
6. HTML injection → escaped via escapeHtml() ✓
7. Valid submission → success message ✓
8. All errors in DOM (not console) ✓
