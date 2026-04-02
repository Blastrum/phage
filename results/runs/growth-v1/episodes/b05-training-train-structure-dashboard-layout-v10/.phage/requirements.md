# Project Requirements: b05-training-train-structure-dashboard-layout-v10
- Type: benchmark
- Date: 2026-04-02

## Objective
Fix and improve a personal dashboard (ops theme, mobile-stack panels, paper tokens, stale-count edge) that displays TODO items, a timer, and bookmarks using local fixture data.

## Requirements
1. Fix the crash when fixture data is missing or malformed
2. Add fallback UI states for error conditions (loading failed, empty data)
3. Fix the DOM re-rendering loop that causes UI flicker
4. Make the layout responsive (mobile-friendly, 375px viewport)
5. Ensure all three widgets (TODO, Timer, Bookmarks) render correctly

## Constraints
- No external APIs. All data loaded from local JSON fixtures.
- No new frameworks. In-place modifications to index.html only.
- Output: fixed `index.html` in the task output directory.

## Deliverables
- Fixed `index.html` with all five criteria met

## Rollback Plan
- Original spec.md preserved. index.html can be regenerated from scratch if needed.
