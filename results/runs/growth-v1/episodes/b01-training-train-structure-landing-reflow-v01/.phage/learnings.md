## [2026-04-02] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Landing page structural rework task with responsive reflow, XSS, validation, and broken link bugs. Applied 3 confirmed learning patterns: textContent for XSS, check all anchors, full file in Codex audit. Variant had "hidden-button" mobile trap — addressed by making submit button width:100% in media query.
### Lesson
When a variant specifies a "hidden-button" mobile trap, ensure all interactive elements (buttons, links) have explicit mobile-friendly sizing (width:100%, adequate padding) in the media query to prevent tap-target issues.
### Category: benchmark/structural_rework
### Occurrence: 1

## [2026-04-02] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Codex final audit returned "revise" requesting runtime browser verification for all acceptance criteria. This is the same pattern seen in prior episodes — CLI-only review cannot verify visual rendering or runtime behavior.
### Lesson
For HTML/CSS tasks, Codex final audit will consistently request runtime verification. This is expected and not a code quality issue. Record as observation, not as requiring code changes.
### Category: benchmark/codex_audit
### Occurrence: 4
