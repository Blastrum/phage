# Implementation Plan

## Task 1: Fix loadFixture error handling
- Wrap `xhr.open/send` in try-catch
- Handle missing file: xhr.status !== 200 AND not file:// success (status 0 with non-empty responseText)
- Handle malformed JSON: wrap `JSON.parse` in separate try-catch
- Return `{ error: true, message: "..." }` on failure instead of crashing
- Guard: check `xhr.responseText` is non-empty before parsing

## Task 2: Add fallback UI for error states
- In `renderTodos`: check for error object → show "Data unavailable" message
- In `renderTodos`: check for empty/null/undefined `data.tasks` → show "No tasks" message
- Guard nested property access: `data && data.tasks && Array.isArray(data.tasks)`
- In `renderBookmarks`: check for error object → show "Data unavailable" message
- In `renderBookmarks`: check for empty/null/undefined `data.bookmarks` → show "No bookmarks" message
- Guard nested property access: `data && data.bookmarks && Array.isArray(data.bookmarks)`
- Error messages styled with muted color for visual consistency

## Task 3: Fix DOM flicker in clock widget
- Replace `innerHTML` with `textContent` for the clock display
- This avoids destroying/recreating DOM nodes every second
- Single textContent assignment: `element.textContent = h + ':' + m + ':' + s`
- No structural HTML change needed — plain text update is sufficient

## Task 4: Make layout responsive
- Add CSS media query: `@media (max-width: 768px)` → `.dashboard { grid-template-columns: 1fr; }`
- Add `overflow-wrap: break-word; word-wrap: break-word;` on `.widget` for mobile text overflow safety
- Add `max-width: 100%; overflow-x: hidden;` on body/html for mobile viewport
- Desktop layout (1280px): unchanged 3-column grid — no modification needed
- Variant note: two-column panel profile and overflow-card edge profile from mutation knobs — apply as appropriate with `max-width` on widget content

## Task 5: Apply variant theme (linen)
- Update `body` background to linen-appropriate palette (warm off-white)
- Keep widget card style consistent with base design
- Minimal change: background color adjustment only

## Task 6: Wrap init block in try-catch
- Top-level init: wrap both `loadFixture` + `render*` calls in try-catch
- On catch: show user-friendly error in the respective widget container
- Ensures no unhandled exceptions reach the console

## File:// Protocol Note
- When opened via `file://`, XHR returns `status === 0` even on success
- `loadFixture` must treat status 0 + non-empty responseText as success
- This prevents false "Data unavailable" on local file access
