# Implementation Plan (revised per Codex review)

## Bug Analysis

| # | Bug | Location | Fix Strategy |
|---|-----|----------|-------------|
| 1 | XSS: raw innerHTML with user input | JS handleSubmit() line 137-138 | Replace innerHTML with textContent/createTextNode. Audit entire page for any other user-input-to-HTML sinks (shared learning: never use innerHTML with user data) |
| 2 | No form validation | JS handleSubmit() | Add empty-field checks for all 3 fields before processing; show visible error message in #form-output area; clear error when user re-submits successfully; block submission until required fields filled |
| 3 | Undefined variable `submissionTimestamp` | JS line 141 | Replace with `new Date().toISOString()`. Full console audit after all edits to confirm zero JS errors |
| 4 | Broken link `#undefined` | Nav line 87 | Change to `#about` and add about section |
| 5 | `#pricing` has no target section | Nav line 85 | Add `id="pricing"` section (shared learning: audit ALL hrefs) |
| 6 | No responsive CSS | Style block | Add media query for mobile; flex-direction: column on .features; min-width: 0 on feature-card; full 375px audit of all containers: nav, hero, features, contact-form, footer |

## Execution Order

1. **Fix navigation links** — Change `#undefined` to `#about`; add `id="about"` section; add `id="pricing"` section; audit all other anchor hrefs in the page
2. **Fix XSS vulnerability** — Replace innerHTML with textContent/createTextNode. Audit all other DOM write paths for user-input sinks
3. **Add form validation** — Check name, email, message all non-empty; display visible error in `#form-output`; clear error on successful submission; block submission until filled
4. **Fix console error** — Replace undefined `submissionTimestamp` with `new Date().toISOString()`
5. **Add responsive CSS** — Media query at 768px; flex-direction column for .features; min-width: 0 on feature-card; overflow-wrap: break-word; audit all containers at 375px (nav, hero, cards, form, footer); adjust padding
6. **Desktop verification** — Verify layout renders correctly at 1280px; fix any layout issues beyond mobile CSS
7. **Submission-path verification** — Test both empty submission (should show error) and valid submission (should show success, no runtime errors)
8. **Console audit** — Confirm zero JavaScript errors after all changes

## Safety Gate Assessment
- No secrets in code
- No destructive operations
- No external API calls
- All changes are in-place edits to single HTML file
- Git commit provides rollback
