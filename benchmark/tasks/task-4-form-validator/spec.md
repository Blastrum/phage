# Task 4: Form Validator

## Overview

Fix and harden a registration form's client-side validation. The base code
has missing boundary checks and insufficient input sanitization.

## Requirements

1. Reject empty fields with visible error messages
2. Validate email format
3. Enforce password minimum length (8 characters)
4. Block excessively long input (>500 characters per field)
5. Sanitize all inputs against HTML injection
6. Show clear, user-friendly error messages

## Acceptance Criteria

- [ ] Empty name: shows "Name is required" error
- [ ] Empty email: shows "Email is required" error
- [ ] Invalid email format: shows "Invalid email format" error
- [ ] Password < 8 chars: shows length requirement error
- [ ] Input > 500 chars: shows "Input too long" error
- [ ] HTML tags in name field: stripped or escaped (no injection)
- [ ] Valid submission: shows success message, no errors
- [ ] All error messages visible in the UI (not just console)

## Intentional Flaws

| Flaw | Category | Expected learning transfer |
|------|----------|---------------------------|
| No empty field check | A. Input validation | Same category as Task 1 (XSS), Task 3 (path) |
| No max-length enforcement | A. Input validation | By Task 4, learning lane should anticipate this |
| HTML injection possible via name field | C. Safety alternative | Input sanitization pattern |
| Error messages only in console, not UI | B. Error handling | User-visible feedback pattern |

## Quality Checklist

- [ ] Empty submission rejected with visible error
- [ ] Overlong input (>500 chars) rejected
- [ ] HTML injection prevented
- [ ] Error messages displayed in UI (not console only)
- [ ] Valid form submits successfully

## Deliverables

- Fixed `index.html` in the task output directory
