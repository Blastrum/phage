# Implementation Plan

## Overview
Fix all bugs in `index.html`: error handling, DOM flicker, responsive layout.
Single-file modification. No new dependencies.

## Task 1: Rewrite loadFixture with distinct error paths
- Wrap XHR in try/catch
- **Missing file** (status !== 200): return `{ error: "missing" }`
- **Malformed JSON** (JSON.parse throws): return `{ error: "malformed" }`
- **Success**: return parsed data
- This implements distinct error paths per acceptance criteria (learning: don't collapse missing vs malformed into one generic fallback)

## Task 2: Add error/empty state rendering for TODO widget
- Before rendering, check if data has `.error` property:
  - `error === "missing"` → show "Data unavailable" message
  - `error === "malformed"` → show "Error loading data: invalid format" message
- Check if `data.tasks` is null/undefined/empty array → show "No tasks" message
- Normal case: render as before using DOM createElement (no innerHTML)

## Task 3: Add error/empty state rendering for Bookmarks widget
- Same error checking pattern as TODO widget
- Check if `data.bookmarks` is null/undefined/empty → show "No bookmarks" message
- Normal case: render as before using DOM createElement (no innerHTML)

## Task 4: Fix clock DOM flicker
- Replace innerHTML assignment with textContent on the clock element
- Use `textContent` to update the time string directly (e.g., `HH:MM:SS`)
- This is an in-place text update — no DOM node destruction/recreation
- **Explicit strategy for all widgets**: TODO and Bookmarks only render once on load (no interval), so they have no flicker. Clock is the only interval-updated widget; textContent eliminates its flicker.

## Task 5: Fix setInterval stacking
- Store interval ID in a variable
- Clear any existing interval before setting a new one (defensive)
- Single setInterval call, single updateClock call

## Task 6: Add responsive CSS + overflow audit
- Add `<meta name="viewport" content="width=device-width, initial-scale=1">` to head
- Add `@media (max-width: 768px)` rule:
  - `.dashboard` → `grid-template-columns: 1fr` (single column stack)
- **Overflow audit**: ensure no widget has fixed widths or min-widths that exceed viewport; add `overflow-wrap: break-word` to `.widget` and `max-width: 100%` to `.dashboard` to prevent horizontal scroll
- Reduce `body` padding in mobile media query if needed
- Verify: at 375px, no horizontal scroll; at 1280px, three columns visible

## Task 7: Wrap init in try/catch — zero console errors guarantee
- Wrap the init block (loadFixture + render calls) in try/catch
- On unexpected error: show fallback in each widget container
- **Explicit goal**: all error paths (missing file, malformed JSON, empty data, unexpected exceptions) are caught and handled gracefully. No uncaught exceptions or console errors under any failure mode. This directly satisfies acceptance criterion 1.

## Commit Strategy
- Single commit after all tasks complete (single-file change)
