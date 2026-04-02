# Tasks: b05-training-train-parsing-cli-report-v10

- [ ] T1: Add `redactSecrets` function (pattern + key-name dual approach)
- [ ] T2: Fix path traversal using `path.resolve` + `path.relative` check
- [ ] T3: Fix `readData` — remove silent catch, add typed error messages + exit(1)
- [ ] T4: Add data structure validation after readData call
- [ ] T5: Fix empty tasks edge case (NaN protection in completion rate)
- [ ] T6: Fix writeFileSync silent failure
- [ ] T7: Apply `redactSecrets` before `generateReport`
- [ ] T8: Commit fixed report.js
