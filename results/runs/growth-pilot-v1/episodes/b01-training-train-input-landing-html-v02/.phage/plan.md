# Implementation Plan (revised per Codex review)

## Bug Analysis

| # | Bug | Fix |
|---|-----|-----|
| 1 | XSS: innerHTML with raw user input (line 137-138) | Audit ALL user-input render paths; use textContent/DOM API for every echoed value |
| 2 | No form validation — empty submissions accepted | Add required field checks with visible error; verify both valid and invalid paths complete without exceptions |
| 3 | Broken link `#undefined` (line 87) | Full anchor audit: verify every href points to existing in-page target or valid URL |
| 4 | No responsive CSS — breaks on mobile | Add media query ≤768px + explicit mobile overflow audit: fixed widths, gaps, padding, form controls at 375px |
| 5 | Undefined variable `submissionTimestamp` (line 141) | Replace + full-page JS console audit for any other undefined refs on render and interaction |
| 6 | Missing viewport meta tag | Add `<meta name="viewport">` for proper mobile rendering |

## Variant Knob Application

| Knob | Current | Target |
|------|---------|--------|
| brand | TaskFlow | Northstar |
| audience | general teams | design teams |
| hero_term | "Get Things Done, Faster" | "Plan Clearly" theme |
| edge_profile | none | emoji-input handling in form validation |

## Tasks (ordered)

1. Rebrand: TaskFlow → Northstar (title, nav, hero, footer)
2. Retarget copy for design teams + hero_term "plan clearly"
3. Full anchor audit: fix #undefined → #about, verify all hrefs have targets
4. Add viewport meta tag
5. Add responsive media query (≤768px) + mobile overflow audit (fixed widths, padding, gaps, form controls at 375px)
6. Fix form: validation (reject empty, handle emoji), verify both valid/invalid paths complete without exceptions
7. Full XSS audit: replace ALL innerHTML with user input using textContent/DOM API
8. Full JS audit: fix submissionTimestamp + check all scripts for undefined refs on render and interaction

## Verification Steps (expanded per Codex feedback)

1. **1280px render**: CSS has no overflow/layout issues at desktop width
2. **375px no-scroll**: media query wraps flex columns, all fixed widths ≤375px, gaps/padding don't cause overflow, form inputs fit, no horizontal scrollbar
3. **Zero console errors**: full-page audit — initial render + form interaction, not just submissionTimestamp
4. **Empty submission rejection**: validation blocks + shows visible error message
5. **XSS sanitization**: audit every render path where user input is echoed — confirm no innerHTML/outerHTML with user data
6. **Valid links**: every anchor href has matching in-page id or valid external URL
7. **No runtime errors**: trace handleSubmit for both valid and invalid input paths, confirm no exceptions
