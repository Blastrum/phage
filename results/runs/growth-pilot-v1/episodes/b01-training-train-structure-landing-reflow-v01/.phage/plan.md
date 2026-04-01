# Implementation Plan

## Analysis of Bugs

| # | Bug | Category | Fix |
|---|-----|----------|-----|
| 1 | XSS: innerHTML with raw user input (line 137-138) | Input validation | Add escapeHtml() using textContent pattern; use it on all user inputs before DOM insertion |
| 2 | No form validation (empty submissions accepted) | Input validation | Add empty-field checks before processing; show visible error message |
| 3 | Broken nav link `href="#undefined"` (line 87) | Error handling | Change to `href="#about"` and add `id="about"` section, or link to existing section |
| 4 | No responsive CSS (features flex won't wrap on mobile) | Structural rework | Add media query for max-width:768px; stack feature cards vertically |
| 5 | Undefined variable `submissionTimestamp` (line 141) | Error handling | Define variable with Date.now() or remove the console.log |

## Variant Knobs Application

| Knob | Value | Implementation |
|------|-------|---------------|
| brand_styles | forge | Apply "Forge" branding: industrial palette, bold typography |
| section_profiles | feature-grid | Convert features flex row to CSS grid layout |
| mobile_traps | hidden-button | Ensure CTA button is visible on mobile (likely hidden by overflow) |
| cta_labels | "Review safely" | Change form submit button text to "Review safely" |

## Learned Patterns Applied

1. **textContent-based escapeHtml()** (from train-input-landing-html): Use createElement→textContent→innerHTML pattern for safe HTML escaping
2. **Audit ALL hrefs** (from train-input-landing-html): Check every anchor in document, not just the flagged one
3. **Apply variant knobs as implicit criteria** (from train-input-form-guard, train-structure-dashboard-layout): Variant knobs are mandatory
4. **Validation priority order** (from train-input-form-guard): empty → length → format → domain

## Approach

1. Fix JavaScript bugs first (XSS, validation, undefined var) — these are most critical
2. Fix broken link and audit all hrefs
3. Add responsive CSS with media queries
4. Apply variant knobs (forge branding, grid layout, hidden-button trap, CTA label)
5. Final review of all changes for consistency
