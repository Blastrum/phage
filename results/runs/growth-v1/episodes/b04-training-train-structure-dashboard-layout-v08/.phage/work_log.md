# Work Log

## Task 1: loadFixture error handling
Rewrote loadFixture with nested try/catch: outer for network errors (XHR), inner for JSON.parse errors. Returns { data, error } object with error.type distinguishing "network" from "parse".

## Task 2: Per-widget fallback UI
Added 4-branch rendering to renderTodos and renderBookmarks: (1) error.type network → "Data unavailable", (2) error.type parse → "Data format error", (3) empty/missing array → "No tasks"/"No bookmarks", (4) normal render. All use textContent.

## Task 3: Fix DOM flicker
Replaced innerHTML clock update with single textContent assignment. No DOM node recreation, no flicker.

## Task 4: Responsive layout
Changed desktop grid to two-column (1fr 1fr) with third widget spanning full width. Added @media (max-width: 768px) for single-column mobile layout.

## Task 5: Variant knobs applied
- finance: Title "Finance Dashboard", finance-themed header
- linen: Background #faf0e6, warm brown color palette (#5c3d2e, #8b7355, etc.)
- two-column: Grid 1fr 1fr with last widget spanning
- stale-count: Subtitle showing "X of Y completed" in TODO widget header

## Task 6: Error-aware init
Init passes loadFixture result objects directly to render functions. Error precedence enforced: error state → empty check → normal render. Dashboard shell renders regardless of data failures.
