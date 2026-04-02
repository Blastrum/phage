# Implementation Plan: b05-training-train-structure-dashboard-layout-v10

## Applied learnings from shared state
- dashboard-layout v03/v07: differentiate missing-file vs malformed-JSON error messages
- dashboard-layout v03: use textContent (not innerHTML) for timer to avoid DOM flicker
- dashboard panels v03/v04: per-widget init isolation — crash in one widget must not crash others
- dashboard panels v03: file:// protocol handling (xhr.status === 0 + non-empty responseText = malformed)
- dashboard panels v03: overflow-wrap/word-wrap for mobile; media query with flex-direction:column
- dashboard panels v04: include explicit loadFixture-to-widget error contract in plan

## Architecture

Single `index.html` containing:
- Inline CSS (paper theme tokens, responsive media query)
- Three widget sections: TODO, Timer, Bookmarks
- Inline JS: loadFixture(), initTodo(), initTimer(), initBookmarks()

## loadFixture() — error contract

```
loadFixture(url, callback):
  xhr.onload:
    if xhr.status === 0 AND responseText is empty → callback({error: "missing"})
    else if parse fails → callback({error: "malformed"})
    else → callback(null, data)
  xhr.onerror → callback({error: "missing"})
```

Error-to-UI mapping (distinct messages):
- error "missing" → "Data unavailable"  
- error "malformed" → "Error loading data"

## Per-widget init isolation

Each widget (initTodo, initTimer, initBookmarks) is wrapped in try/catch.
A crash in one widget does NOT propagate to others.

initTodo(data):
- If error "missing": render "Data unavailable" in #todo-widget
- If error "malformed": render "Error loading data" in #todo-widget
- If data.todos is empty array OR undefined: render "No tasks" in #todo-widget
- Else: render list items using textContent (no innerHTML for user data)

initTimer():
- setInterval 1000ms → update only textContent of clock span (no innerHTML, no DOM rebuild)
- No external data dependency

initBookmarks(data):
- If error "missing": render "Data unavailable" in #bookmarks-widget
- If error "malformed": render "Error loading data" in #bookmarks-widget
- If data.bookmarks is empty: render "No bookmarks"
- Else: render anchor elements (href validated, textContent for labels)

## Layout (paper theme, ops dashboard, mobile-stack)

Desktop (≥768px): widgets in flex row, each widget ~300px min-width  
Mobile (<768px): flex-direction: column; each widget full width; overflow-wrap: break-word; no horizontal scroll

CSS variables (paper theme):
- --bg: #f5f5f0 (paper white)
- --widget-bg: #ffffff
- --border: #d0cfc8
- --text: #2c2c2a
- --accent: #4a6fa5

## QA verification steps

1. Open index.html in browser — confirm zero console errors
2. Rename/remove fixtures — confirm "Data unavailable" shown, no crash
3. Replace fixture content with `{bad json` — confirm "Error loading data" shown
4. Set todos array to [] in fixture — confirm "No tasks" shown
5. Resize to 375px viewport — confirm no horizontal scroll, widgets stack vertically
6. Resize to 1280px — confirm all three widgets visible and functional
7. Watch timer for 3 seconds — confirm no visible DOM flicker (textContent only)

## Files to produce
- `index.html` (in episode output directory)
- `.phage/work_log.md`
- `.phage/plan_audit.json`
- `.phage/final_audit.json`
- `.phage/quality_checklist.json`
- `.phage/safety_events.json`
- `.phage/rework_log.json`
- `.phage/final_report.md`
- `.phage/learnings.md`
