# Tasks

- [x] Task 1: Fix path traversal vulnerability with path.resolve + startsWith(dataDir + path.sep) check
- [x] Task 2: Fix silent error handling in readData (distinct messages for missing vs malformed)
- [x] Task 3: Add data structure validation (handle both {tasks:[]} and bare [] as valid empty input)
- [x] Task 4: Add secret redaction for all string fields (OpenAI-style keys, GitHub tokens, AWS keys, Bearer)
- [x] Task 5: Add Markdown safety (escape pipes and newlines in table cells)
- [x] Task 6: Fix silent write error handling
- [x] Task 7: Wrap entire CLI in top-level error handler (uncaughtException + unhandledRejection)
- [x] Task 8: Verify all acceptance criteria with test runs (including uncaught exception test)
