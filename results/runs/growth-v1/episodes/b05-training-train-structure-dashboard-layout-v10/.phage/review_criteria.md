# Review Criteria: b05-training-train-structure-dashboard-layout-v10

## Acceptance Criteria (binary yes/no)

1. Dashboard loads without console errors when opened with all fixture files present
2. Missing fixture file: page shows "Data unavailable" fallback message, does NOT crash or show blank widget
3. Malformed JSON fixture: page shows distinct error message (not "Data unavailable"), does NOT show blank screen
4. Empty TODO list: shows "No tasks" message, does NOT show blank widget
5. No DOM flicker: timer/clock updates use textContent (not innerHTML), no full DOM rebuild per tick
6. Mobile viewport (375px): no horizontal scroll; widgets stack vertically (flex-direction: column or block)
7. All three widgets (TODO, Timer, Bookmarks) are visible and functional at 1280px desktop width

## Out of Scope
- Server-side rendering or build tooling changes
- Adding new frameworks or npm packages
- Modifying fixture data files themselves
- Network/API calls of any kind
