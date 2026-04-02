# Implementation Plan

## Overview
Fix 5 intentional flaws in a landing page HTML file. Apply confirmed learning patterns from prior same-family episodes (v03/v05/v06/v07).

## Variant Knobs
- brand_styles: forge → dark gradient palette
- section_profiles: cta-heavy → prominent CTA button with "Start now" label
- mobile_traps: stack-break → flex containers must switch to column layout
- cta_labels: "Start now"

## Tasks

### Task 1: Copy base file
Copy `base/index.html` to episode output directory as starting point.

### Task 2: Fix XSS vulnerability (Criterion 5)
Replace `innerHTML` with `textContent`-based DOM construction for form output. Create elements via `document.createElement`, set text via `textContent`, append to output container. This prevents all XSS injection including Unicode edge cases.

**Verification**: Static analysis — confirm no `innerHTML` assignment with user-derived values anywhere in the file.

### Task 3: Add form validation (Criteria 4, 7)
Add validation before form processing: check all three fields (name, email, message) are non-empty after `trim()`. Display visible error message via textContent on the `#form-output` element. Prevent submission when invalid.

**Verification**: Static analysis — confirm `trim()` + empty check on all 3 fields, error message displayed via textContent.

### Task 4: Fix broken anchor link (Criterion 6)
Change `href="#undefined"` to `href="#about"`. Audit ALL anchor hrefs on the page — add missing target sections (`#pricing`, `#about`) if they don't exist.

**Verification**: List all `href="#..."` values and confirm each has a matching `id="..."` element in the page.

### Task 5: Fix console error (Criterion 3)
Remove or replace `console.log(submissionTimestamp)` which references an undefined variable. Replace with a valid log statement using existing variables.

**Verification**: Static analysis — grep for undeclared variable references. Confirm no `submissionTimestamp` or other undefined references.

### Task 6: Add responsive CSS (Criteria 1, 2)
Add `<meta name="viewport">` tag. Add media query at `max-width: 768px`:
- `.features` → `flex-direction: column`
- `nav` → `flex-direction: column; align-items: flex-start`
- Nav links container → `flex-direction: column`
- `.hero h1` → smaller font-size
- `.contact-form button` → `width: 100%`
- All sections → reduced padding
- Apply stack-break trap fix: ALL flex containers switch to column layout

**Verification**: Static analysis — confirm `<meta name="viewport">` present, media query covers all flex containers, no fixed-width elements that could cause horizontal scroll at 375px.

### Task 7: Apply variant knobs
- brand_styles (forge): Update gradient to forge-themed dark palette
- cta_labels: Change submit button text to "Start now"
- section_profiles (cta-heavy): Ensure prominent CTA placement

### Task 8: Desktop QA (Criterion 1)
Static verification at 1280px: confirm no layout-breaking CSS (no fixed widths > viewport, max-width constraints in place, flex layout intact).

**Verification**: Confirm `.features` has `max-width: 1200px` with `margin: 0 auto`, all content sections have adequate padding.
