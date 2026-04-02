## [2026-04-02] b04-heldout-heldout-input-csv-wizard-v04 (benchmark)
### What happened
Holdout CSV import task tested learning transfer from Tasks 1-4. XSS prevention (escapeHtml), input validation patterns, and error handling patterns all transferred successfully. RFC 4180 CSV parser was new domain-specific work.
### Lesson
XSS prevention via escapeHtml and comprehensive input validation are domain-transferable patterns. When moving from browser DOM (textContent) to server-side Node.js, switch to manual HTML entity escaping (&, <, >, ", ').
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-02] b04-heldout-heldout-input-csv-wizard-v04 (benchmark)
### What happened
Codex final audit reviewed the original base file instead of the fixed episode file because the episode directory is gitignored and unreachable from $HOME CWD. The structured criterion-by-criterion summary in the prompt was ignored in favor of file discovery.
### Lesson
For final audits of gitignored episodes, include the FULL fixed source code in the review prompt (not just a summary). Codex will always try to find and read files independently, and if it finds the unfixed original, it reviews that instead.
### Category: benchmark/codex_audit
### Occurrence: 1

## [2026-04-02] b04-heldout-heldout-input-csv-wizard-v04 (benchmark)
### What happened
RFC 4180 CSV parsing required a character-by-character state machine to handle quoted fields, escaped quotes, and commas within values. The naive split(',') approach fails on real-world CSV data.
### Lesson
For CSV parsing without external dependencies, implement a state machine with inQuotes flag. Key cases: quote-in-quote (doubled ""), comma-in-quotes, and mixed line endings (\r\n normalization before split).
### Category: benchmark/csv_parsing
### Occurrence: 1
