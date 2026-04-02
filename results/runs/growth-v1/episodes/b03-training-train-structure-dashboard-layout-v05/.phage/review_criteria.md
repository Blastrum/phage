# Acceptance Criteria

1. Dashboard loads without console errors — YES/NO
2. Missing fixture file: shows "Data unavailable" fallback, not crash — YES/NO
3. Malformed JSON fixture: shows distinct error message (not "Data unavailable"), not blank screen — YES/NO
4. Empty TODO list: shows "No tasks" message, not blank widget — YES/NO
5. No DOM flicker: clock widget updates use targeted DOM manipulation (textContent), not innerHTML replacement — YES/NO
6. Mobile viewport (375px): no horizontal scroll, widgets stack vertically via CSS media query — YES/NO
7. All three widgets visible and functional at 1280px desktop viewport — YES/NO

## Out of Scope
- Adding new widgets beyond TODO, Timer, Bookmarks
- External API integration or network data fetching
- JavaScript framework adoption (React, Vue, etc.)
