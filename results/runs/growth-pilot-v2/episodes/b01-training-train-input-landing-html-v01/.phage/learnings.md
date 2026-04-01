## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Landing page had 4 intentional flaws: XSS via innerHTML, missing responsive CSS, broken #undefined link, no form validation. All fixed in single pass.
### Lesson
Always use escapeHtml() or textContent when rendering user input to DOM. Never use innerHTML with raw user strings. Add viewport meta tag and overflow-x:hidden as baseline for any responsive page.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Codex plan review flagged that fixing only the known broken link (#undefined) was insufficient — all anchor hrefs should be audited for valid targets.
### Lesson
When fixing broken links, audit ALL anchor hrefs in the document, not just the ones mentioned in the bug report. Add matching id attributes for every fragment link target.
### Category: benchmark/error_handling
### Occurrence: 1
