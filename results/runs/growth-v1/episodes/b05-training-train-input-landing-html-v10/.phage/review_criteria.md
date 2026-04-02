# Acceptance Criteria: b05-training-train-input-landing-html-v10

## In Scope
1. Page renders without visual errors at 1280px width — YES/NO
2. Mobile viewport (375px): no horizontal scroll — YES/NO
3. Console: zero JavaScript errors on page load and on form submission — YES/NO
4. Contact form: rejects empty submissions with visible error message — YES/NO
5. Contact form: sanitizes input against XSS (no raw HTML injection via innerHTML) — YES/NO
6. All anchor hrefs resolve (no `#undefined`, no hash pointing to non-existent id) — YES/NO
7. Form/script: no runtime errors on submission — YES/NO

## Out of Scope
- Adding new external frameworks or CDN dependencies
- Changing visual design beyond bug fixes
- Server-side form handling (static HTML only)
- Adding new pages or navigation destinations beyond fixing broken anchors
