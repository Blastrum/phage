# Project Requirements: b04-training-train-structure-dashboard-layout-v08
- Type: benchmark
- Date: 2026-04-02

## Objective
Fix and improve a personal dashboard that displays TODO items, a timer, and bookmarks using local fixture data. Apply variant mutations: finance theme, two-column layout, linen color tokens, stale-count edge profile.

## Requirements
1. Fix the crash when fixture data is missing or malformed
2. Add fallback UI states for error conditions (loading failed, empty data)
3. Fix the DOM re-rendering loop that causes UI flicker
4. Make the layout responsive (mobile-friendly)
5. Ensure all three widgets (TODO, Timer, Bookmarks) render correctly
6. Apply variant knobs: finance dashboard type, two-column panel profile, linen theme tokens, stale-count edge profile

## Constraints
- No external APIs. All data from local JSON fixtures
- All changes must be in-place modifications (no new frameworks)
- Single index.html file

## Deliverables
- Fixed index.html in the task output directory

## Rollback Plan
- Git revert to previous commit
