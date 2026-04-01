# Acceptance Criteria: b01-training-train-structure-dashboard-layout-v01

## Pass/Fail Criteria (binary)

1. Dashboard loads without console errors — YES/NO
2. Missing fixture file: shows "Data unavailable" fallback, not crash — YES/NO
3. Malformed JSON fixture: shows error message, not blank screen — YES/NO
4. Empty TODO list: shows "No tasks" message, not blank widget — YES/NO
5. No DOM flicker: widget updates don't cause visible re-render flash — YES/NO
6. Mobile viewport (375px): no horizontal scroll, widgets stack vertically — YES/NO
7. All three widgets visible and functional at 1280px — YES/NO

## Out of Scope

1. Server-side rendering or backend changes
2. Adding new widget types beyond TODO, Timer, Bookmarks
3. Adding build tools, frameworks, or external dependencies
