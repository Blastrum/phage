# Work Log

## Task 1: Rewrite loadFixture
Wrapped XHR in try/catch. Returns `{error:"missing"}` for non-200 status, `{error:"malformed"}` for JSON.parse failures.
File: index.html

## Task 2: TODO widget error/empty states
Added checks for data.error (missing/malformed) and empty/null tasks array. Shows distinct messages for each.
File: index.html

## Task 3: Bookmarks widget error/empty states
Same pattern as TODO. Shows "Data unavailable", "Error loading data: invalid format", or "No bookmarks".
File: index.html

## Task 4: Fix clock DOM flicker
Replaced innerHTML with textContent on clock element. No DOM node destruction/recreation.
File: index.html

## Task 5: Fix setInterval stacking
Added clockIntervalId variable. Clear before set. Single interval instance.
File: index.html

## Task 6: Responsive CSS + overflow audit
Added viewport meta tag, @media query for max-width 768px, min-width:0 on widgets, overflow-wrap, max-width:100% on dashboard, reduced body padding on mobile.
File: index.html

## Task 7: Init try/catch
Wrapped loadFixture+render calls in try/catch. Falls back to error state on unexpected exceptions.
File: index.html
