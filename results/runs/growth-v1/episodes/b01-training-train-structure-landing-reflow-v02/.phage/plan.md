# Implementation Plan

## Bug Analysis

6 bugs identified in index.html:

| # | Bug | Line(s) | Fix Strategy |
|---|-----|---------|-------------|
| 1 | No responsive CSS — features flex layout breaks at mobile widths, nav overflows | 22-32, 36-42 | Add media query at max-width:768px: stack features vertically, wrap nav, ensure overflow safety |
| 2 | Broken link `href="#undefined"` | 87 | Change to `href="#about"` and add an About section, OR remove the link. Will add minimal About section |
| 3 | `#pricing` link has no matching section | 85 | Add minimal Pricing section with `id="pricing"` |
| 4 | No form validation — empty submissions allowed | 130-142 | Add validation: check name, email, message are non-empty (trimmed). Show visible error in DOM |
| 5 | XSS via innerHTML with raw user input | 137-138 | Replace innerHTML with textContent-based output (learning: DOM-based textContent preferred) |
| 6 | Undefined variable `submissionTimestamp` | 141 | Replace with `new Date().toISOString()` |

## Responsive Strategy (variant: overflow-nav)

The variant's mobile_traps is "overflow-nav", meaning the nav bar overflows on mobile.

Media query additions at `@media (max-width: 768px)`:
- Nav: flex-wrap:wrap, justify-content:center, gap for spacing
- Nav links container: flex-wrap:wrap, margin-top on small screens
- Hero: reduce h1 font-size, reduce padding
- Features: flex-direction:column
- Feature cards: min-width:0, overflow-wrap:break-word (learning: overflow safety)
- Contact form: width adjustments
- Submit button: width:100% (learning: mobile tap targets)

## Form Validation Strategy

- Check each field is non-empty after trim
- Basic email format check (contains @ and .)
- Display error messages in DOM using textContent (not innerHTML)
- On success, display confirmation using textContent
- Define `submissionTimestamp` properly

## XSS Prevention

- Use textContent exclusively for user-generated content display (confirmed pattern)
- Never use innerHTML with user input

## Link Audit (learning: check ALL anchors)

Current anchors: #features, #pricing, #undefined, #contact
- #features → exists (line 97) ✓
- #pricing → MISSING → add section
- #undefined → BROKEN → fix to #about, add section
- #contact → exists (line 112) ✓
