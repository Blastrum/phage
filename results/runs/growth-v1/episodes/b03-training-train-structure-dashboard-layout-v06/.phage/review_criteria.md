# Acceptance Criteria

1. Dashboard loads without console errors — no uncaught exceptions on initial load with valid fixture data
2. Missing fixture file: shows "Data unavailable" fallback message, does not crash or show blank screen
3. Malformed JSON fixture: shows distinct error message (not same as missing), does not show blank screen
4. Empty TODO list: shows "No tasks" message, does not show blank widget
5. No DOM flicker: clock widget updates use textContent (not innerHTML), no visible re-render flash
6. Mobile viewport (375px): no horizontal scroll, widgets stack vertically via CSS media query
7. All three widgets (TODO, Timer, Bookmarks) visible and functional at 1280px desktop width

## Out of Scope
- Backend/server-side changes
- Adding new widget types
- Changing the data format of fixture JSON files
