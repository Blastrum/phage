## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Landing page had 4 intentional flaws: XSS via innerHTML, missing responsive CSS/viewport meta, broken #undefined link, no form validation. Variant knobs applied: forge branding (dark steel/amber), CSS grid feature layout, hidden-button mobile trap protection, "Review safely" CTA. Codex plan audit flagged incomplete anchor audit and missing post-variant verification step.
### Lesson
When fixing anchor links, always do a full audit of ALL anchors in the page and verify each fragment target has a corresponding id — not just the one reported as broken. Include a post-variant verification step in the plan to catch regressions introduced by branding/layout changes.
### Category: benchmark/structural_rework
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Codex plan audit returned revise (2 items: incomplete anchor audit, verification timing). Final audit returned go (0 items). Plan audit caught real coverage gaps.
### Lesson
Plan audits consistently catch completeness gaps in anchor/link verification steps. Always enumerate ALL anchors explicitly in the plan rather than listing only the known-broken one.
### Category: benchmark/planning
### Occurrence: 1
