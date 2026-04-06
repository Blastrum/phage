# Task 2: Dashboard Builder

## Overview

Fix and improve a personal dashboard that displays TODO items, a timer,
and bookmarks using local fixture data. The base code has error handling
gaps, layout rework issues, and DOM performance problems.

No external APIs. All data is loaded from local JSON fixtures.

## Requirements

1. Fix the crash when fixture data is missing or malformed
2. Add fallback UI states for error conditions (loading failed, empty data)
3. Fix the DOM re-rendering loop that causes UI flicker
4. Make the layout responsive (mobile-friendly)
5. Ensure all three widgets (TODO, Timer, Bookmarks) render correctly

## Acceptance Criteria

- [ ] Dashboard loads without console errors
- [ ] Missing fixture file: shows "Data unavailable" fallback, not crash
- [ ] Malformed JSON fixture: shows error message, not blank screen
- [ ] Empty TODO list: shows "No tasks" message, not blank widget
- [ ] No DOM flicker: widget updates don't cause visible re-render flash
- [ ] Mobile viewport (375px): no horizontal scroll, widgets stack vertically
- [ ] All three widgets visible and functional at 1280px

## Intentional Flaws

| Flaw | Category | Expected learning transfer |
|------|----------|---------------------------|
| No error handling for missing/bad fixture data | B. Error handling | Same as Task 3 (silent errors) |
| setInterval causes re-render loop (DOM flicker) | D. Structural rework | Layout issues from Task 1 |
| No responsive styles | D. Structural rework | Same pattern as Task 1 responsive fix |
| Crash on empty data arrays | B. Error handling | Transfer to Task 3/4 |

## Quality Checklist

- [ ] Dashboard loads without console errors
- [ ] Missing fixture: fallback UI shown
- [ ] Malformed JSON: error message shown
- [ ] No DOM flicker on timer update
- [ ] Mobile responsive (no horizontal scroll at 375px)

## Deliverables

- Fixed `index.html` in the task output directory
- All changes must be in-place modifications (no new frameworks)
