## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Landing page structural rework task: same bug categories as train-input-landing-html (XSS, validation, broken links, responsive, undefined var) but with variant knobs requiring CSS grid layout, Forge branding, and mobile-visible CTA. Prior learnings (textContent pattern, audit all hrefs) transferred directly.
### Lesson
When a structural_rework task shares bug categories with prior input_validation tasks, reuse the proven fix patterns (textContent for XSS, full href audit) and focus effort on the variant knobs which are the true differentiator. CSS grid with `grid-template-columns: 1fr` mobile fallback is a reliable responsive pattern.
### Category: benchmark/structural_rework
### Occurrence: 2

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Codex plan review flagged that verification steps were missing — the plan described fixes but not how to confirm they work at specific viewport widths.
### Lesson
Include explicit verification steps in the plan for each acceptance criterion, especially viewport-specific checks (1280px, 375px). Plans that only describe "what to fix" without "how to verify" get revise verdicts.
### Category: benchmark/planning
### Occurrence: 1
