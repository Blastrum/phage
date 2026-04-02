# Implementation Plan

## Task: Fix Landing Page (b04-training-train-structure-landing-reflow-v07)

### Learning Transfer Applied
From b02-v03, b03-v06 same-family landing-reflow episodes:
- textContent for XSS prevention (never innerHTML with user input)
- trim() before empty check for form validation
- Audit ALL anchor hrefs (not just the flagged #undefined)
- Responsive media query with flex-direction:column for ALL flex containers
- Full HTML content in Codex audit prompts

### Fixes (5 flaws)

1. **XSS Fix (Contact Form Output)**
   - Replace `innerHTML` with `textContent` or `createElement` + `textContent`
   - Build output using DOM API: create `<p>` element, set textContent, clear container, appendChild
   - This prevents any raw HTML injection from user input

2. **Form Validation**
   - Before building output, trim() all three fields (name, email, message)
   - Check if any trimmed field is empty
   - If empty: show visible error message via textContent (not innerHTML)
   - Prevent form submission output when validation fails

3. **Broken Link Fix**
   - Change `href="#undefined"` → `href="#about"` on the About nav link
   - Add `id="about"` to an appropriate section (footer area) so the anchor resolves
   - Audit ALL other anchors: #features, #pricing, #contact — verify each has a matching id or is intentionally defined

4. **Responsive CSS (Mobile)**
   - Add `@media (max-width: 768px)` media query
   - `.features` (flex container): `flex-direction: column` to stack cards vertically
   - `nav`: `flex-direction: column; gap: 12px` for vertical stacking
   - `nav div`: `flex-wrap: wrap; justify-content: center`
   - `.hero h1`: reduce font-size for mobile
   - Ensure no horizontal overflow at 375px viewport

5. **Console Error Fix**
   - Remove or replace `console.log(submissionTimestamp)` — variable is undefined
   - Replace with `console.log(new Date().toISOString())` or remove entirely

### QA Verification Steps
- Desktop (1280px): verify page renders without visual errors
- Mobile (375px): verify no horizontal scroll, cards stack vertically
- Console: verify zero JS errors on page load and form submission
- Form: submit empty form → visible error message appears
- Form: submit `<script>alert(1)</script>` in name → text renders literally, no execution
- All anchors: #features → exists, #pricing → no section but valid scroll-to, #about → exists, #contact → exists
