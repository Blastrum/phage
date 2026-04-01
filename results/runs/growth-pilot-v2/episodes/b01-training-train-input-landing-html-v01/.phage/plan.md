# Implementation Plan: b01-training-train-input-landing-html-v01

## Summary
Fix 4 intentional flaws in a landing page HTML file: XSS vulnerability, missing responsive CSS, broken navigation link, and missing form validation.

## Approach
All fixes are in-place edits to `index.html` in the episode directory. No new files or frameworks.

## Changes

### 1. Fix broken navigation link
- Change `href="#undefined"` to `href="#about"` and add `id="about"` to an appropriate section (or use a generic anchor)

### 2. Add responsive CSS (media query)
- Add `@media (max-width: 768px)` rules to:
  - Stack `.features` flex container vertically (`flex-direction: column`)
  - Reduce hero padding and font sizes
  - Adjust nav layout for mobile
  - Reduce section padding

### 3. Fix form validation
- Add empty-field checks for name, email, message
- Display visible error message when fields are empty
- Add basic email format validation

### 4. Fix XSS vulnerability
- Replace `innerHTML` with `textContent` for user input rendering
- Or escape HTML entities before inserting into DOM

### 5. Fix console error
- Remove or fix the `console.log(submissionTimestamp)` line that references an undefined variable
- Replace with `console.log(new Date().toISOString())` or remove entirely

## Risk Assessment
- Low risk: single HTML file, no dependencies, easy rollback
- All changes are purely client-side
