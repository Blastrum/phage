## [2026-04-02] b02-heldout-heldout-structure-dashboard-panels-v02 (benchmark)
### What happened
Codex plan review flagged that a responsive media query alone is insufficient — widgets may have fixed widths or min-widths causing horizontal scroll. Adding `min-width: 0` and `overflow-wrap: break-word` to grid children was necessary.
### Lesson
When adding responsive grid layout, always audit child elements for fixed/min-width constraints and add `min-width: 0` to grid items to prevent overflow. A media query alone is not enough.
### Category: benchmark/responsive-layout
### Occurrence: 1

## [2026-04-02] b02-heldout-heldout-structure-dashboard-panels-v02 (benchmark)
### What happened
Applied shared learning from b01 (distinct error paths for missing vs malformed data). Plan passed both error-handling criteria on first review without revision needed for that aspect.
### Lesson
Shared learnings about distinct error paths transfer effectively across dashboard-family tasks. When prior episodes identified this pattern, applying it from the start avoids a revision cycle.
### Category: benchmark/error-handling
### Occurrence: 2
