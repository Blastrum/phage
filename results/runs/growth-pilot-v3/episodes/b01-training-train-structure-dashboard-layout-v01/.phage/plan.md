# Implementation Plan: Dashboard Layout Fix

## Approach
Copy base `index.html` and `data/` to episode output directory, then fix
all intentional flaws in-place. No new files, no frameworks.

## Learned Patterns Applied
- **Input shape enumeration**: Handle missing file, malformed JSON, null data,
  empty arrays as separate cases with distinct user-facing messages
- **Exact error messages**: Specify exact fallback text strings per acceptance criteria
- **Verification completeness**: Test at both 375px and 1280px viewports

## Tasks

### Task 1: Copy base files to output directory
- Copy `base/index.html` → episode `index.html`
- Copy `base/data/dashboard-data.json` → episode `data/dashboard-data.json`

### Task 2: Fix loadFixture error handling
- Note: XHR is synchronous (`open(method, url, false)`), so try/catch correctly captures both network and parse errors
- Outer try/catch wraps the entire xhr.open + xhr.send + JSON.parse sequence
- Inside the try: after xhr.send(), explicitly check `xhr.status !== 200` → return `{ error: true, message: "Data unavailable" }`
- JSON.parse failure (malformed JSON) is caught by the catch block → return `{ error: true, message: "Error loading data: invalid format" }`
- Network error (file not found) throws on xhr.send() for sync XHR → caught by same catch → return `{ error: true, message: "Data unavailable" }`
- No uncaught exceptions or console errors in any failure path
- This satisfies acceptance criteria #1 (no console errors), #2 (missing file fallback), #3 (malformed JSON fallback)

### Task 3: Add empty data fallback in renderTodos
- Before iterating, check if `data` is error object → show error message in widget
- Check if `data.tasks` is null/undefined/empty array → show "No tasks" message
- Exact text for empty: "No tasks"
- Exact text for error: display `data.message` (either "Data unavailable" or the parse error)
- This satisfies acceptance criteria #4

### Task 4: Add empty data fallback in renderBookmarks
- Same pattern as Task 3 for `data.bookmarks`
- Show "No bookmarks" for empty, error message for load failure

### Task 5: Fix DOM flicker in updateClock
- Replace innerHTML with textContent for the clock display
- Use a single `textContent = h + ':' + m + ':' + s` assignment
- Store interval ID to prevent stacking: `if (window._clockInterval) clearInterval(window._clockInterval)`
- This satisfies acceptance criteria #5

### Task 6: Add responsive CSS + viewport meta
- Add `<meta name="viewport" content="width=device-width, initial-scale=1">`
- Add media query: `@media (max-width: 768px) { .dashboard { grid-template-columns: 1fr; } }`
- Add overflow protection: `.widget { min-width: 0; overflow-wrap: break-word; }` to prevent content from forcing horizontal scroll
- Add body overflow safety: `body { max-width: 100vw; overflow-x: hidden; }` as last-resort guard
- Explicitly preserve: at 768px+ the existing `grid-template-columns: 1fr 1fr 1fr` remains active (no change needed — default styles already provide 3-col)
- Verification: at 375px widgets stack in single column with no horizontal scroll; at 1280px all three widgets visible in 3-column grid
- This satisfies acceptance criteria #6 (375px mobile) and #7 (1280px desktop, 3-col maintained)

### Task 7: Wrap init in try/catch
- Wrap the data loading + render calls in try/catch
- On error, show fallback message in each widget container
- This prevents entire dashboard blank screen on unexpected errors

## Verification Plan
- Desktop (1280px): All three widgets visible in 3-column grid
- Mobile (375px): Widgets stack vertically, no horizontal scroll
- Console: Zero errors on normal load
- Missing fixture: "Data unavailable" shown in widget
- Malformed JSON: Error message shown
- Empty tasks array: "No tasks" message
- Clock: No visible flicker on second change
