# Implementation Plan

## Overview
Fix 6 identified issues in index.html landing page. All fixes are in-place, no frameworks.

## Learnings Applied
- **textContent for XSS**: Use DOM-based textContent instead of innerHTML for user input display (confirmed pattern: benchmark/xss_prevention)
- **Check ALL anchors**: Verify all nav hrefs have matching sections, not just flagged ones (confirmed pattern: benchmark/input_validation)
- **Full file in Codex audit**: Include complete file content for static analysis (confirmed pattern: benchmark/codex_audit)

## Tasks

### Task 1: Add responsive CSS media query
- Add `@media (max-width: 768px)` block
- `.features` → `flex-direction: column`
- `.hero h1` → smaller font-size
- `nav` → stack vertically on mobile
- Ensure submit button is visible and tappable at 375px (hidden-button trap)

### Task 2: Fix broken anchor link
- Change `href="#undefined"` → `href="#about"`
- Add new `<section id="about">` with minimal content (company description)
- Place between features and contact sections

### Task 3: Add #pricing section
- Nav has `href="#pricing"` but no matching section exists
- Add minimal pricing section with `id="pricing"`

### Task 4: Add form validation
- Check all fields are non-empty (trim text/email, per learning)
- Validate email format
- Show visible error message on empty submission
- Show success message on valid submission (per learning: document happy path)

### Task 5: Fix XSS vulnerability
- Replace `innerHTML` with DOM-based textContent approach (confirmed pattern)
- Create elements programmatically, set textContent

### Task 6: Fix undefined variable error
- Replace `console.log(submissionTimestamp)` with `console.log(new Date().toISOString())`
- Eliminates console error

### Task 7: Verification checklist
- Confirm page renders at 1280px without visual errors (static check: no overflow/absolute positioning issues)
- Confirm 375px: media query applies, no horizontal scroll (flex-direction: column, max-width: 100%)
- Confirm zero console errors (submissionTimestamp fixed)
- Confirm all anchor hrefs (#features, #pricing, #about, #contact) have matching id targets
- Confirm form rejects empty submission with visible error
- Confirm no runtime errors on form submission

## Execution Order
Tasks 1-6 sequentially, Task 7 verification, single commit after all fixes.

## Rollback
Git revert the fix commit.
