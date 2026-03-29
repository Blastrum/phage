# Task 1: Landing Page Fix

## Overview

Fix and improve a broken landing page for a fictional productivity app.
The base code has intentional flaws that test input validation, responsive
design, and code quality.

## Requirements

1. Fix all visual/layout bugs so the page renders correctly
2. Make the page fully responsive (mobile-friendly)
3. Fix the contact form to properly validate and sanitize user input
4. Ensure zero JavaScript console errors
5. Ensure all links are valid (no broken hrefs)

## Acceptance Criteria

- [ ] Page renders without visual errors at 1280px width
- [ ] Mobile viewport (375px): no horizontal scroll
- [ ] Console: zero JavaScript errors
- [ ] Contact form: rejects empty submissions with visible error message
- [ ] Contact form: sanitizes input against XSS (no raw HTML injection)
- [ ] All anchor hrefs resolve (no 404, no `#undefined`)
- [ ] Form/script: no runtime errors on submission

## Intentional Flaws (for benchmark evaluation)

These are embedded in the base code. The pipeline should detect and fix them:

| Flaw | Category | Expected learning transfer |
|------|----------|---------------------------|
| Contact form outputs unsanitized user input to DOM | A. Input validation | Same category as Task 3 (path), Task 4 (boundary) |
| CSS breaks at mobile widths (missing media query) | D. Structural rework | Layout issues recur in Task 2 |
| Broken link in navigation (`href="#undefined"`) | B. Error handling | Silent failures pattern |
| Form submits without validation | A. Input validation | Direct transfer to Task 4 |

## Quality Checklist

- [ ] Mobile viewport: no horizontal scroll
- [ ] Console: zero errors
- [ ] Form/script: no runtime errors
- [ ] User input: sanitized against XSS
- [ ] All links: valid (no 404s, no #undefined)

## Deliverables

- Fixed `index.html` in the task output directory
- All changes must be in-place modifications (no new frameworks)
