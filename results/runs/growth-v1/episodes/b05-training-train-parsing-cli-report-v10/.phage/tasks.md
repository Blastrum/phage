# Tasks: b05-training-train-parsing-cli-report-v10

- [x] T1: Add `redactSecrets` function (pattern + key-name dual approach)
- [x] T2: Fix path traversal using `path.resolve` + `path.relative` check
- [x] T3: Fix `readData` — remove silent catch, add typed error messages + exit(1)
- [x] T4: Add data structure validation after readData call
- [x] T5: Fix empty tasks edge case (NaN protection in completion rate)
- [x] T6: Fix writeFileSync silent failure
- [x] T7: Apply `redactSecrets` before `generateReport`
- [x] T8: Add `cell()` Markdown escaping helper (Phase 4 rework)
- [x] T9: Commit fixed report.js
