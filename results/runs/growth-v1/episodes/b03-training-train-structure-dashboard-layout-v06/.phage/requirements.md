# Project Requirements: b03-training-train-structure-dashboard-layout-v06
- Type: benchmark
- Date: 2026-04-02

## Objective
Fix and improve a personal dashboard that displays TODO items, a timer, and bookmarks using local fixture data. The base code has error handling gaps, layout rework issues, and DOM performance problems.

## Requirements
1. Fix the crash when fixture data is missing or malformed
2. Add fallback UI states for error conditions (loading failed, empty data)
3. Fix the DOM re-rendering loop that causes UI flicker
4. Make the layout responsive (mobile-friendly)
5. Ensure all three widgets (TODO, Timer, Bookmarks) render correctly

## Constraints
- No external APIs. All data is loaded from local JSON fixtures.
- All changes must be in-place modifications (no new frameworks)
- Fixed `index.html` in the task output directory

## Deliverables
- Fixed `index.html` with all bugs resolved

## Rollback Plan
- Git revert to pre-fix commit

## Growth Variant Metadata
- Episode ID: b03-training-train-structure-dashboard-layout-v06
- Variant Seed: 6
- Difficulty: mutation
- Trap Signature: structural-rework|layout-consistency|widget-order
- Mutation Knobs: dashboard_types=support, panel_profiles=mobile-stack, theme_tokens=clay, edge_profiles=stale-count
