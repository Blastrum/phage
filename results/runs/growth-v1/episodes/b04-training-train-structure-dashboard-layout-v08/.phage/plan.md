# Implementation Plan

## Overview
Fix a personal dashboard (index.html) with TODO, Timer, and Bookmarks widgets.
Apply variant mutations: finance dashboard type, two-column panel profile, linen theme tokens, stale-count edge profile.

Dashboard shell is static HTML — no build system or framework involved.

## Step 1: Fix loadFixture with try/catch error handling
- Wrap XHR + JSON.parse in try/catch
- Distinguish network errors (XHR status !== 200) from parse errors (JSON.parse failure)
- Return `{ data: parsed, error: null }` on success
- Return `{ data: null, error: "Data unavailable" }` for network/missing file errors
- Return `{ data: null, error: "Data format error" }` for malformed JSON

**Verification**: Static analysis confirms try/catch wraps both XHR.send() and JSON.parse(). Error object returned with descriptive message.

## Step 2: Add per-widget fallback UI
- renderTodos (4 branches):
  1. error.type === "network" → show "Data unavailable"
  2. error.type === "parse" → show "Data format error"
  3. data.tasks missing, not array, or empty → show "No tasks"
  4. Normal render
- renderBookmarks (4 branches):
  1. error.type === "network" → show "Data unavailable"
  2. error.type === "parse" → show "Data format error"
  3. data.bookmarks missing, not array, or empty → show "No bookmarks"
  4. Normal render
- Fallback messages use textContent (not innerHTML) to prevent XSS
- Each fallback is a styled `<p>` element with muted color

**Verification (static)**: Confirms four branches per widget function. All text output uses textContent.
**Verification (runtime)**: Open index.html; rename data file → "Data unavailable"; corrupt JSON → "Data format error".

## Step 3: Fix DOM flicker on timer update
- Replace innerHTML-based clock update with textContent on a single element
- Use textContent assignment instead of rebuilding DOM nodes
- Keep single setInterval (no stacking)

**Verification**: Static analysis confirms clock element uses textContent assignment, not innerHTML. No createElement/removeChild cycles.

## Step 4: Make layout responsive
- Add CSS media query for max-width: 768px
- Change grid-template-columns from `1fr 1fr 1fr` to `1fr` on mobile
- Ensure no horizontal overflow at 375px viewport
- Apply two-column panel profile at desktop (variant knob): `1fr 1fr` with third widget spanning full width

**Verification**: Static analysis confirms @media query present with max-width breakpoint. Grid changes to single column. No fixed-width elements that would cause overflow.

## Step 5: Apply variant knobs
- dashboard_types: finance → Update title to "Finance Dashboard", add finance-themed styling
- panel_profiles: two-column → Desktop grid uses `1fr 1fr` with third widget full-width span
- theme_tokens: linen → Apply linen background color (#faf0e6) and complementary palette
- edge_profiles: stale-count → Add visual indicator for stale/done task count in TODO widget header

**Verification**: Static analysis confirms title text, grid layout, color values, and stale-count display match variant knobs.

## Step 6: Update initialization with error propagation contract
- Wrap loadFixture calls in error-aware flow
- Pass error info to render functions for fallback display
- **Error precedence**: error state (network/parse) checked FIRST → empty-data check SECOND → normal render LAST
- Malformed fixtures must show "Data format error", never "No tasks"/"No bookmarks"
- Ensure dashboard shell always renders even if all data fails

**Verification (static)**: Init section uses error-aware loadFixture return values with explicit precedence. Dashboard container always present.
**Verification (runtime)**: Open in browser with no console errors. All three widgets visible at 1280px. No horizontal scroll at 375px.
