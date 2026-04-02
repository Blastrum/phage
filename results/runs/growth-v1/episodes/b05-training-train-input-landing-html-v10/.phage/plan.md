# Implementation Plan: b05-training-train-input-landing-html-v10
## (Revised per Codex plan audit feedback)

## Prior Learning Applied
From shared learnings (train-input-landing-html family, v03/v04/v06 pattern):
- Use `textContent` (never `innerHTML`) for user-controlled output
- Trim inputs before empty check to catch whitespace-only submissions
- Audit ALL anchor hrefs, not just the flagged ones
- Add `@media` query with `flex-direction: column` for all flex containers
- Remove undefined JS variables entirely
- Include full HTML in Codex audit prompts

## Fixes (all in index.html, in-place)

### Fix 1: XSS — Replace innerHTML with safe DOM manipulation
**Location**: `handleSubmit` function
**Change**: Build output node with `document.createElement` + `textContent` instead of `innerHTML`

### Fix 2: Form Validation — Reject empty/whitespace submissions
**Location**: `handleSubmit` function, before DOM output
**Change**: Trim each field (name, email, message); if any is empty, show visible error message via textContent and return early

### Fix 3: Broken link #undefined → #about
**Location**: Nav (`href="#undefined"`)
**Change**: Change to `href="#about"`, add `id="about"` to the footer element

### Fix 4: Missing anchor target for #pricing
**Location**: Nav (`href="#pricing"`)
**Change**: Add a minimal `<section id="pricing">` between features and contact

### Fix 5: Responsive CSS — Full layout audit at 375px
**Location**: `<style>` block
**Change**: Add `@media (max-width: 768px)` covering ALL potentially overflowing blocks:
- `.features { flex-direction: column; }` — prevents flex row overflow
- `.hero { padding: 40px 20px; }` + `h1 { font-size: 32px; }` — prevents hero text overflow
- `nav { flex-wrap: wrap; padding: 12px 20px; }` — prevents nav overflow
- `body { overflow-x: hidden; }` — catch-all for any subpixel overflow

### Fix 6: Console error — Remove undefined variable
**Location**: `handleSubmit` (`console.log(submissionTimestamp)`)
**Change**: Remove this line entirely

## Full Anchor Audit (all hrefs in document)
| Anchor | Target ID | Status after fix |
|--------|-----------|-----------------|
| `#features` | `<section id="features">` exists | PASS |
| `#pricing` | Will add `<section id="pricing">` | PASS after Fix 4 |
| `#about` | Will add `id="about"` to footer | PASS after Fix 3 |
| `#contact` | `<section id="contact">` exists | PASS |

## QA Plan (explicit, covers all criteria)
1. **Desktop 1280px**: load page, verify all sections render, no horizontal scroll, nav/features/hero display correctly
2. **Mobile 375px**: verify no horizontal scroll; verify `.features` stacks vertically; verify nav wraps/stacks; verify hero text readable
3. **Console — page load**: open browser console, load page → expect zero errors
4. **Console — empty submit**: click Send with all fields empty → error message displayed via textContent, zero console errors
5. **Console — valid submit**: fill name/email/message, click Send → success message displayed, zero console errors
6. **XSS test**: enter `<img src=x onerror=alert(1)>` as name → message renders as literal text, no alert fires, no HTML injected
7. **Anchor audit**: click each nav link (#features, #pricing, #about, #contact) → each scrolls to correct section; no #undefined remains
8. **Runtime verification**: no `ReferenceError`, `TypeError`, or uncaught exceptions on load or submission

## No Safety Gates Expected
- No file deletion or destructive ops
- No external API calls or network requests
- No secrets in code
