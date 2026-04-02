# Project Requirements: b05-training-train-input-landing-html-v10
- Type: benchmark
- Date: 2026-04-02

## Objective
Fix and improve a broken landing page for a fictional productivity app (TaskFlow / Pine brand, design teams audience). The base code has intentional flaws testing input validation, responsive design, and code quality.

## Requirements
1. Fix all visual/layout bugs so the page renders correctly
2. Make the page fully responsive (mobile-friendly, 375px viewport: no horizontal scroll)
3. Fix the contact form to properly validate and sanitize user input
4. Ensure zero JavaScript console errors
5. Ensure all links are valid (no broken hrefs, no #undefined)

## Constraints
- All changes must be in-place modifications to index.html
- No new frameworks or external libraries
- No destructive file operations

## Deliverables
- Fixed `index.html` in the task output directory

## Rollback Plan
- The original base file is preserved at benchmark/generated/growth-v1/b05-training-train-input-landing-html-v10/base/index.html
- Git history tracks all changes

## Known Flaws (from spec)
| Flaw | Category |
|------|----------|
| Contact form outputs unsanitized user input to DOM (XSS via innerHTML) | A. Input validation |
| CSS breaks at mobile widths (missing media query) | D. Structural rework |
| Broken link in navigation (href="#undefined") | B. Error handling |
| Form submits without validation (no empty check) | A. Input validation |
| Undefined JS variable (submissionTimestamp) causes console error | B. Error handling |
| href="#pricing" points to non-existent section | B. Error handling |
