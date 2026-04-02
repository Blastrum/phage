# Acceptance Criteria

1. Dashboard loads without console errors
2. Missing fixture file: shows "Data unavailable" fallback, not crash
3. Malformed JSON fixture: shows error message, not blank screen
4. Empty TODO list: shows "No tasks" message, not blank widget
5. No DOM flicker: widget updates don't cause visible re-render flash
6. Mobile viewport (375px): no horizontal scroll, widgets stack vertically
7. All three widgets visible and functional at 1280px

## Out of Scope
- Adding new widgets or features beyond the three existing ones
- Server-side rendering or build tooling
- External API integration or network data fetching
