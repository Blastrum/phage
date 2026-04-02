# Implementation Plan

## Overview
Fix 4 categories of bugs in a single-file dashboard (index.html): error handling, fallback UI, DOM flicker, and responsive layout. Apply variant knobs (steel theme, staggered-cards, empty-panel edge profile).

## Approach

### 1. Error-Safe Data Loading
Replace synchronous `loadFixture()` with a try/catch wrapper that distinguishes:
- **Network/file error** (XHR status !== 200): return `{ error: "unavailable" }`
- **JSON parse error** (malformed): return `{ error: "malformed" }`
- **Success**: return parsed data

Learning applied: b01 lesson — distinct error paths for missing vs malformed, not a single generic fallback.

### 2. Fallback UI for All Widgets
Each render function checks for error/empty conditions before rendering:
- **TODO widget**: If error → show "Data unavailable" or "Error: malformed data". If `tasks` array missing/empty → show "No tasks".
- **Bookmarks widget**: Same pattern — "Data unavailable" / "Error: malformed data" / "No bookmarks".
- **Timer widget**: No fixture dependency, but wrap in try/catch for safety.

All fallback messages use `textContent` (not innerHTML) per XSS prevention pattern.

### 3. DOM Flicker Fix (All Widgets)
- **Clock**: Replace `innerHTML = '<span>...'` with direct `textContent` update on the clock element. No DOM destruction/recreation per tick.
- **TODO widget**: Already uses createElement (no flicker issue). Confirmed no innerHTML with dynamic data.
- **Bookmarks widget**: Already uses createElement. Confirmed no innerHTML with dynamic data.
- **setInterval cleanup**: Store interval ID; though single-page so no actual leak, it's cleaner.

Learning applied: b01 lesson — document update strategy for EVERY widget, not just the one being fixed.

### 4. Responsive Layout (Mobile-First)
Add CSS media query at `max-width: 768px`:
- `.dashboard` grid switches to `grid-template-columns: 1fr` (single column, vertical stack)
- Widgets get full width, adequate padding
- No horizontal scroll at 375px viewport

### 5. Variant Knob Application
- **steel theme**: Adjust color palette to steel grey tones (#4a5568 headings, #2d3748 body, #e2e8f0 backgrounds)
- **staggered-cards**: Add slight vertical offset alternation to widget cards via nth-child margins
- **empty-panel edge profile**: Ensure empty data states render gracefully (covered by fallback UI)
- **growth dashboard type**: Title reflects "Growth Dashboard"

### 6. Verification (expanded per Codex review)
- **Criterion 1 (no console errors)**: Verify all code paths use try/catch; no unhandled exceptions possible from missing/malformed data
- **Criterion 2 (missing fixture)**: loadFixture returns `{ error: "unavailable" }` when XHR fails; renderTodos/renderBookmarks show "Data unavailable" text via textContent
- **Criterion 3 (malformed JSON)**: loadFixture catches JSON.parse SyntaxError; returns `{ error: "malformed" }`; renderers show distinct "Error: malformed data" message
- **Criterion 4 (empty TODO)**: renderTodos checks `!data.tasks || data.tasks.length === 0` and shows "No tasks" message
- **Criterion 5 (no DOM flicker)**: updateClock sets `textContent` directly on the existing `#clock` element — no innerHTML, no DOM node destruction/recreation per tick
- **Criterion 6 (mobile 375px)**: CSS `@media (max-width: 768px)` sets `grid-template-columns: 1fr`; verify no fixed-width elements cause horizontal overflow
- **Criterion 7 (desktop 1280px)**: 3-column grid layout with all widgets visible at default viewport

## Risk Assessment
- Low risk: single HTML file, all changes in-place
- No external dependencies, no network calls
- Rollback: git revert
