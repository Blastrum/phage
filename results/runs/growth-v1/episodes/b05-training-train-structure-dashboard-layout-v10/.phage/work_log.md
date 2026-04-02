# Work Log: b05-training-train-structure-dashboard-layout-v10

## T1-T2: HTML structure + CSS (paper theme + responsive)
Wrote index.html with paper theme CSS variables. Desktop flex row; mobile media query at 767px sets flex-direction:column, min-width:0, overflow-wrap:break-word. No horizontal scroll at 375px.

## T3: loadFixture() with error distinction
Async XHR callback. Missing → {error:"missing"} → "Data unavailable". Malformed JSON → {error:"malformed"} → "Error loading data". file:// protocol (status 0 + empty responseText) treated as missing.

## T4-T6: Per-widget inits with isolation
Each initTodo/initBookmarks wrapped in try/catch. Empty array check (data.tasks.length===0) renders "No tasks"/"No bookmarks". initTimer uses textContent only — no innerHTML, no DOM rebuild per tick. DOMContentLoaded wires all three; crash in one does not affect others.
