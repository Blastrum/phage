# Tasks: task-3-cli-report

- [x] T1: Fix missing inputPath check (exit if no arg provided)
- [x] T2: Fix path traversal — resolve and verify against dataDir
- [x] T3: Fix readData() silent catch — stderr + exit(1) on fs error
- [x] T4: Fix readData() silent catch — descriptive message on JSON parse error
- [x] T5: Fix generateReport() — validate data and data.tasks before use
- [x] T6: Fix generateReport() — handle empty tasks array (valid empty report, header+separator always present)
- [x] T7: Fix writeFileSync silent catch — stderr + exit(1)
- [x] T8: Add top-level uncaughtException handler and try/catch around main
- [ ] T9: Commit fixed report.js
