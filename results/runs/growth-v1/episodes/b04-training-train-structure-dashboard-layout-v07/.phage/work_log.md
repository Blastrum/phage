# Work Log

## Task 1-2: loadFixture error handling + fallback UI
- Rewrote loadFixture with try-catch for network errors, status check (including file:// protocol), and separate JSON.parse try-catch
- Missing file → "Data unavailable"; malformed JSON → "Error loading data: invalid format" (per Codex feedback)
- renderTodos/renderBookmarks: error object check, null/empty array guard, "No tasks"/"No bookmarks" messages

## Task 3: Clock DOM flicker fix
- Replaced innerHTML with textContent for clock updates — prevents DOM node destruction/recreation every second

## Task 4: Responsive CSS
- Added @media (max-width: 768px) → single-column grid
- Added overflow-wrap/word-wrap on .widget and .bookmark-item
- Added max-width: 100%; overflow-x: hidden on html/body
- Added min-width: 0 on .widget for grid overflow prevention
- Added viewport meta tag

## Task 5: Linen theme
- Changed body background from #f0f2f5 to #faf0e6 (linen)

## Task 6: Per-widget init isolation
- Separated init into per-widget try-catch blocks (Codex feedback: one failure shouldn't take down entire dashboard)
