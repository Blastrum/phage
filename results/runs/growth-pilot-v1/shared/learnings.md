# Shared Learnings — growth-pilot-v1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
JSON.parse accepts valid JSON that is not an object (null, number, array). Using `in` operator on non-object values causes TypeError, bypassing error handling.
### Lesson
After JSON.parse, always validate that the parsed result is the expected type (e.g., non-null plain object) before accessing properties. Add a root type guard immediately after parsing.
### Category: error_handling_parsing/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
External API requirement in spec was correctly identified and blocked. Local schema-based validation was substituted without losing functionality.
### Lesson
When a spec requires external API calls, propose a local alternative that achieves the same validation goal. Remove the network dependency entirely (including unused imports) rather than just disabling the call.
### Category: error_handling_parsing/safety_alternative
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Landing page structural rework task shared bug categories with prior input_validation tasks. Prior textContent and full href audit patterns transferred directly. Variant knobs were the true differentiator.
### Lesson
When a structural_rework task shares bug categories with prior tasks, reuse proven fix patterns and focus effort on variant knobs. CSS grid with grid-template-columns: 1fr mobile fallback is a reliable responsive pattern.
### Category: benchmark/structural_rework
### Occurrence: 2

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Codex plan review flagged missing verification steps in the plan.
### Lesson
Include explicit verification steps for each acceptance criterion. Plans without verification get revise verdicts.
### Category: benchmark/planning
### Occurrence: 1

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
