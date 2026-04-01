# Work Log

## T1-T2: CSS + escapeHtml
Added `.field-error` CSS class, `.input-error` border styling, per-field `<span>` error elements.
Added `escapeHtml()` function escaping &, <, >, ", '.
File: index.html

## T3-T4: Validation rewrite
Rewrote handleSignup: clearErrors() at start, empty field checks (name/email/password), max-length >500, email regex, password >=8 chars.
Removed console-only error path. All errors displayed in DOM. Success uses escapeHtml.
File: index.html

## T5: Summit branding
Updated title to "Sign Up - Summit", heading to "Create Account - Summit".
File: index.html
