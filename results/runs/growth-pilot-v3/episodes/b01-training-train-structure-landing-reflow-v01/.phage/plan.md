# Implementation Plan

## Identified Flaws (from spec + code inspection)

| # | Flaw | Category | Fix |
|---|------|----------|-----|
| 1 | Contact form outputs unsanitized user input via innerHTML | Input validation / XSS | Add escapeHtml() function, use it when rendering output |
| 2 | CSS breaks at mobile widths (no media query, no viewport meta) | Structural rework | Add viewport meta tag + media query for <=600px with flex-direction:column. Add min-width:0 and overflow-wrap:break-word on flex children |
| 3 | Broken nav link `href="#undefined"` | Error handling | Change to `href="#about"` and add corresponding `id="about"` section or use existing section |
| 4 | Form submits without validation | Input validation | Add empty-field check for name, email, message. Show visible error message "Please fill in all fields." |
| 5 | Console error: `submissionTimestamp` undefined variable | Error handling | Replace with `new Date().toISOString()` |
| 6 | Variant: hidden-button mobile trap | Structural rework | Ensure CTA button is visible and accessible at mobile widths |

## Variant Knob Application
- brand_styles=forge → Apply forge-themed color palette (dark steel/amber tones)
- section_profiles=feature-grid → Convert features section from flex row to CSS grid
- mobile_traps=hidden-button → Ensure the submit button does NOT get hidden/clipped on mobile
- cta_labels="Review safely" → Change submit button text to "Review safely"

## Execution Order
1. Add viewport meta tag (prerequisite for responsive)
2. Fix broken #undefined link → #about
3. Full anchor audit: enumerate ALL `a[href]` elements, verify each fragment target has a matching `id` element, fix any missing targets
4. Add escapeHtml() utility function
5. Add form validation (empty field checks with visible error: "Please fill in all fields.")
6. Fix XSS: replace innerHTML with escapeHtml() + textContent/safe HTML construction
7. Fix console error: replace submissionTimestamp with Date timestamp
8. Add try/catch around handleSubmit event handler (learned from previous episodes)
9. Add responsive media query (@media max-width:600px) with flex-direction:column, min-width:0, overflow-wrap:break-word
10. Apply variant knobs (forge branding, feature-grid, hidden-button protection, CTA label)
11. Post-variant final verification: desktop at 1280px, mobile at 375px (no horizontal scroll), zero console errors, all links valid — explicitly after all variant changes are applied

## Risk Assessment: LOW
- Single HTML file, all changes in-place
- No external dependencies
- No destructive operations
