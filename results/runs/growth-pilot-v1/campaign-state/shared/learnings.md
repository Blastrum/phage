## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Landing page had 5 bugs: XSS via innerHTML, missing form validation, broken nav link, no responsive CSS, undefined JS variable. All fixed in single HTML file.
### Lesson
When fixing anchor links, always audit ALL hrefs in the document — not just the one mentioned in the bug description. Add target sections if missing.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
XSS fix required escaping user input before DOM insertion. Used textContent-based escapeHtml() helper.
### Lesson
For HTML sanitization without libraries, the textContent→innerHTML pattern (create element, set textContent, read innerHTML) is the safest inline approach.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Codex final audit could not access files outside HOME directory in sandbox mode.
### Lesson
When running Codex review on projects outside $HOME, include the full file content in the review prompt rather than expecting Codex to read it from disk.
### Category: benchmark/tooling
### Occurrence: 1

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Form validation task required fixing 5 bug categories: empty checks, max-length, email format, password length, and XSS via innerHTML. Applied textContent sanitization pattern from previous task.
### Lesson
For form validation tasks, implement validation in priority order: empty → length bounds → format → domain rules. This prevents cascading errors and keeps error messages relevant.
### Category: benchmark/input_validation
### Occurrence: 2

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Variant knobs (trim-space, friendly tone, Harbor brand) required integrating spec metadata into the implementation, not just fixing bugs.
### Lesson
Always read variant_meta.json and apply all mutation knobs (brand, edge_profiles, error_tones) before considering the task complete. These are implicit acceptance criteria.
### Category: benchmark/variant_compliance
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
CLI report tool had path traversal, silent failures, no input validation, and secret leakage. Codex review caught that all output fields must be sanitized (not just name/status) and that secret patterns need broader coverage.
### Lesson
When redacting secrets from output, route ALL data fields through the redaction function — not just the ones that "obviously" contain text. Numeric fields can also carry secret strings in malformed input.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Plan review flagged that startsWith-based path traversal check is insufficient. path.relative containment check is more robust.
### Lesson
For path traversal prevention, use `path.relative(baseDir, resolved)` and check if result starts with `..` or is absolute. Do not rely on `startsWith` alone — it fails on boundary cases like `/data-evil/`.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Dashboard had 5 bugs: crash on missing/malformed fixture, no empty-state UI, DOM flicker from innerHTML timer, no responsive CSS. Codex plan review required distinguishing missing-file vs parse-error states explicitly.
### Lesson
When loading external data with XHR, always return structured error objects (e.g., { data, error: 'missing'|'parse_error' }) rather than null — this enables distinct fallback UI for different failure modes.
### Category: benchmark/error_handling
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Timer widget caused DOM flicker by using innerHTML to recreate span elements every second.
### Lesson
For frequently updating text (clocks, counters), use textContent on a cached element reference instead of innerHTML. Add font-variant-numeric: tabular-nums to prevent layout shifts from variable-width digits.
### Category: benchmark/structural_rework
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Landing page structural rework task shared bug categories with prior input_validation tasks (XSS, validation, broken links). Prior textContent and full href audit patterns transferred directly. Variant knobs (Forge branding, CSS grid, mobile CTA, custom label) were the true differentiator.
### Lesson
When a structural_rework task shares bug categories with prior tasks, reuse proven fix patterns and focus effort on variant knobs. CSS grid with grid-template-columns: 1fr mobile fallback is a reliable responsive pattern.
### Category: benchmark/structural_rework
### Occurrence: 2

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Codex plan review flagged missing verification steps — plan described fixes but not how to confirm them at specific viewport widths.
### Lesson
Include explicit verification steps in the plan for each acceptance criterion, especially viewport-specific checks. Plans that only describe what to fix without how to verify get revise verdicts.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Variant knobs (finance, dense-grid, paper, stale-count) needed to be applied as implicit requirements beyond the stated bugs.
### Lesson
Variant knobs from variant_meta.json are implicit acceptance criteria. Check for and apply all knobs (theme, layout density, edge indicators, branding) before marking execution complete.
### Category: benchmark/variant_compliance
### Occurrence: 2
