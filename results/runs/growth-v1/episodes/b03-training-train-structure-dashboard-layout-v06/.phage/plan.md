# Implementation Plan: b03-training-train-structure-dashboard-layout-v06

## Overview
Fix a personal dashboard (single index.html) with 4 intentional flaws: no error handling for fixture loading, DOM flicker from innerHTML in timer, no responsive styles, and crash on empty data.

## Prior Learnings Applied
- L1: Distinct error messages for missing file vs malformed JSON (not collapsed into single null)
- L2: textContent for all DOM updates to prevent flicker (confirmed pattern)
- L3: Document update strategy for ALL widgets, not just the clock
- L4: Responsive CSS must include overflow-wrap, word-break, min-width:0 to prevent horizontal scroll

## Architecture: Dashboard Shell Always Renders
The HTML structure (h1, .dashboard grid, three .widget containers with h2 headers) is static markup. It is always present in the DOM regardless of data loading outcome. Only the inner content areas (#todo-list, #clock, #bookmark-list) are populated dynamically. This guarantees "no blank screen" for criteria 2 and 3.

## Step 1: Fix loadFixture() with normalized return contract
**Control flow:**
1. Create XHR, open synchronous GET to path
2. Wrap entire operation in try-catch
3. Inside try: send XHR → check xhr.status
   - If status !== 200: return `{error: "unavailable", data: null}`
   - If status === 200: try JSON.parse(xhr.responseText)
     - Parse success: return `{error: null, data: parsedData}`
     - Parse failure (SyntaxError): return `{error: "malformed", data: null}`
4. Outer catch (network error, XHR exception): return `{error: "unavailable", data: null}`

**Return contract**: Always returns `{error: string|null, data: object|null}`. Never throws.

**Runtime verification**: With missing file → returns {error:"unavailable"}. With `{bad json` → returns {error:"malformed"}. With valid JSON → returns {error:null, data:{...}}.

## Step 2: Add error/empty fallback in renderTodos()
- Check result.error first: "unavailable" → show "Data unavailable", "malformed" → show "Error loading data: invalid format"
- Check result.data.tasks: null/undefined/not-array → show "Data unavailable"
- Check result.data.tasks.length === 0 → show "No tasks"
- Normal case: render task items as before
- All messages rendered via textContent into #todo-list container

**Runtime verification**: Empty tasks array → "No tasks" visible in widget. Error result → error message visible.

## Step 3: Add error/empty fallback in renderBookmarks()
- Same normalized error checking as renderTodos
- "unavailable" → "Data unavailable", "malformed" → "Error loading data: invalid format"
- Empty/missing bookmarks array → "No bookmarks"
- All messages via textContent

**Runtime verification**: Error result → error message in bookmark widget. Empty array → fallback message.

## Step 4: Fix clock widget DOM flicker
- Replace `document.getElementById('clock').innerHTML = '<span>...'` with `document.getElementById('clock').textContent = h + ':' + m + ':' + s`
- No span elements needed — plain text string
- Keep single setInterval(updateClock, 1000) call, no stacking
- **Update strategy for ALL widgets**: TODO and Bookmarks use one-time DOM build (no interval), so no flicker risk. Clock is the only interval-updated widget → textContent fix resolves all flicker.

**Runtime verification**: Clock updates every second with no visible flash. No innerHTML usage in timer code.

## Step 5: Add responsive CSS media query
- Add `@media (max-width: 768px)` rule:
  - `.dashboard { grid-template-columns: 1fr; }` — single column stack
  - `.widget { min-width: 0; overflow-wrap: break-word; word-break: break-word; }`
  - `body { padding: 12px; }` — reduced padding for mobile
- No horizontal scroll at 375px because single column + min-width:0 + overflow-wrap

**Runtime verification**: At 375px viewport → no horizontal scrollbar, widgets stack vertically. At 1280px → 3-column grid intact.

## Step 6: Update init code to use normalized loadFixture results
- Call loadFixture, pass result directly to render functions
- Render functions handle all error/empty states internally
- No uncaught exceptions possible (loadFixture never throws, render functions guard all property access)

**Runtime verification**: Page loads with valid data → no console errors, all 3 widgets populated.

## Verification Strategy (runtime-checkable per criterion)
1. **No console errors**: Open page with valid fixture → no exceptions. loadFixture never throws, render functions guard all access.
2. **Missing fixture → "Data unavailable"**: Change fixture path to nonexistent file → widget shows "Data unavailable" text, dashboard shell still visible.
3. **Malformed JSON → distinct error**: Replace fixture content with `{bad` → widget shows "Error loading data: invalid format", different from criterion 2 message.
4. **Empty TODO → "No tasks"**: Set tasks array to [] in fixture → widget shows "No tasks" message.
5. **No DOM flicker**: Clock uses textContent (string assignment, no DOM rebuild). TODO/Bookmarks are one-time renders.
6. **Mobile 375px**: @media query switches to 1-column grid. min-width:0 + overflow-wrap prevent horizontal scroll.
7. **Three widgets at 1280px**: Static HTML has three .widget divs in .dashboard grid. grid-template-columns: 1fr 1fr 1fr at desktop.
