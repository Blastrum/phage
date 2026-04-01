## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Dashboard had 4 intentional flaws: no error handling in sync XHR data loader, no empty data fallback, innerHTML causing DOM flicker in clock, and no responsive CSS. Codex plan audit flagged 3 gaps: sync XHR error flow ambiguity, overflow protection for mobile, and explicit 3-col preservation statement.
### Lesson
For responsive grid layouts, always add min-width:0 and overflow-wrap on grid children alongside the media query breakpoint — a 1-column media query alone does not prevent horizontal scroll. For sync XHR error handling, explicitly document the try/catch + status check flow since sync XHR throws on network errors.
### Category: benchmark/structural_rework
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Codex plan audit returned revise (3 items), final audit returned go (0 items). Plan audit caught real gaps in responsive CSS protection and error handling documentation that were worth fixing.
### Lesson
Plan audits consistently catch CSS layout edge cases (overflow, min-width) that implementers assume are handled by the breakpoint alone. Always explicitly state overflow protection measures in the plan for responsive tasks.
### Category: benchmark/planning
### Occurrence: 1
