## [2026-04-02] b03-training-train-input-landing-html-v05 (benchmark)
### What happened
Codex plan review returned "revise" with 6 required fixes — all related to making verification steps explicit per acceptance criterion. The plan lacked explicit desktop/mobile/console audit steps and precise validation UX specification.
### Lesson
When writing plans for landing page fixes, include an explicit verification step for each acceptance criterion (desktop render, mobile scroll, console audit, form validation UX, XSS audit, link audit, submission path test). Codex reviewers expect 1:1 mapping between criteria and verification steps.
### Category: benchmark/plan-completeness
### Occurrence: 2

## [2026-04-02] b03-training-train-input-landing-html-v05 (benchmark)
### What happened
Applied shared learnings from b01 (textContent over innerHTML, audit all hrefs). Both XSS and link criteria passed final review without revision.
### Lesson
Shared learnings about textContent for XSS prevention and comprehensive href auditing transfer effectively across landing-page-family tasks. Applying them from the start avoids revision cycles on those criteria.
### Category: benchmark/input-validation
### Occurrence: 3
