# Learnings — b01-training-train-input-landing-html-v02

## [2026-04-01] b01-training-train-input-landing-html-v02 (benchmark)
### What happened
Codex plan review correctly identified that fixing only known bugs is insufficient — a full audit of each category (anchors, XSS render paths, console errors, mobile overflow) is needed to satisfy acceptance criteria comprehensively.
### Lesson
When acceptance criteria use absolute terms ("zero errors", "all links valid", "no XSS"), plan a full audit of each category rather than fixing only known instances. Include explicit verification steps for every criterion.
### Category: benchmark/planning
### Occurrence: 2

## [2026-04-01] b01-training-train-input-landing-html-v02 (benchmark)
### What happened
Prior lessons on textContent XSS fix and full href audit from the v01 structural rework task transferred directly. The same patterns (createElement+textContent, anchor audit, responsive media query) applied without modification.
### Lesson
Landing page fix patterns are highly reusable across variants. When a new variant shares bug categories with a completed task, apply proven patterns first and focus effort on variant-specific knobs (branding, audience, edge profiles).
### Category: input_validation/landing_page
### Occurrence: 1
