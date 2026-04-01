# Implementation Plan

## Overview
Fix 5 intentional flaws in a vanilla JS dashboard: error handling, DOM flicker, responsive layout, and empty state handling. All fixes are in-place modifications to a single index.html file.

## Learning Applied
- **benchmark/xss_prevention**: Use textContent for DOM output (already used in base code for labels — maintain this pattern, do not introduce innerHTML for user data).
- **benchmark/codex_audit**: Include full file content in audit prompts for static analysis. Note that sample fixture data is intentional test data, not real secrets.

## Tasks

### Task 1: Fix loadFixture() error handling
- Wrap XHR + JSON.parse in try/catch
- Return null on failure (network error, 404, malformed JSON)
- This prevents the entire dashboard from crashing when fixture is unavailable

### Task 2: Add fallback UI for missing/malformed data
- In init section, check if loadFixture returned null
- If null: render "Data unavailable" message in todo-list and bookmark-list containers
- Use textContent (not innerHTML) for fallback messages

### Task 3: Handle empty data arrays
- In renderTodos: check if data.tasks is empty/null/undefined → show "No tasks" message
- In renderBookmarks: check if data.bookmarks is empty/null/undefined → show "No bookmarks" message

### Task 4: Fix DOM flicker in clock widget
- Replace innerHTML-based clock update with textContent
- Use a single text string (HH:MM:SS) instead of creating span elements each second
- This eliminates the full DOM replacement that causes visible flicker

### Task 5: Add responsive CSS
- Add media query for max-width 768px
- Change grid to single column layout on mobile
- Ensure no horizontal scroll at 375px viewport

### Task 6: Git commit
- Stage only index.html
- Commit with descriptive message

## Risk Assessment
- Low risk: all changes are CSS + vanilla JS in a single file
- No external dependencies
- No secrets or sensitive data involved
- Fixture data (dashboard-data.json) contains only sample task/bookmark entries
