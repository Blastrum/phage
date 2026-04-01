# Acceptance Criteria

1. Page renders without visual errors at 1280px width
2. Mobile viewport (375px): no horizontal scroll
3. Console: zero JavaScript errors
4. Contact form: rejects empty submissions with visible error message
5. Contact form: sanitizes input against XSS (no raw HTML injection)
6. All anchor hrefs resolve (no 404, no `#undefined`)
7. Form/script: no runtime errors on submission

## Out of Scope
- Backend form submission handling
- Adding new pages or routes
- JavaScript framework adoption
- Performance optimization beyond bug fixes
