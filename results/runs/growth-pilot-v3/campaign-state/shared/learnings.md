## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Landing page had 4 intentional flaws: XSS via innerHTML, missing responsive CSS, broken #undefined link, no form validation. All fixed in single pass with variant branding applied (Pine/students/emoji-input).
### Lesson
Always use escapeHtml() or textContent when rendering user input to DOM. Never use innerHTML with raw user strings. Add viewport meta tag and proper media queries (not just overflow-x:hidden) as baseline for responsive pages.
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Codex plan review flagged 4 gaps: desktop validation step missing, console audit too narrow, link audit incomplete, no try/catch guard on submit handler.
### Lesson
When planning form/page fixes, always include: (1) explicit desktop AND mobile verification steps, (2) full console audit not just known errors, (3) audit ALL anchors not just reported ones, (4) try/catch around event handlers.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-input-landing-html-v01 (benchmark)
### What happened
Codex final audit timed out because CWD was $HOME and the reviewer searched the entire filesystem instead of the project directory.
### Lesson
Codex exec with CWD=$HOME on Windows can time out searching non-project directories. This is a known limitation when the project is in a gitignored subtree. Record as unavailable and proceed for low-risk tasks.
### Category: benchmark/tooling
### Occurrence: 1

## [2026-04-01] b01-training-train-input-form-guard-v01 (benchmark)
### What happened
Form validation task required adding empty-field checks, max-length guards, email format validation, password length check, HTML sanitization, and UI-visible error messages. Codex plan audit flagged that exact error message strings and sanitization flow detail were missing from the plan.
### Lesson
Always specify exact user-facing error message strings in the plan when acceptance criteria include specific text. For sanitization, explicitly state both the sanitization method AND the rendering method (textContent vs innerHTML).
### Category: benchmark/input_validation
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
CLI report tool had path traversal via unsanitized path.join, silent error swallowing in catch blocks, no data validation, and secrets passed through to output. Codex plan review caught 5 gaps; final review caught bare-array input not handled.
### Lesson
For path traversal prevention, use path.relative() boundary check (reject if starts with '..'), not startsWith on resolved paths. Always handle both expected schema shapes (object with field AND bare array) when acceptance criteria say "empty input". Apply secret redaction recursively to entire data object.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Codex plan and final audits both returned 'revise' — plan flagged 5 items, final flagged 1 item (bare array handling). Both rounds caught real gaps.
### Lesson
When spec says "empty input", enumerate all valid empty shapes (empty object, empty array, object-with-empty-field) in the plan explicitly. Cross-model audits consistently catch edge-case schema handling.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
CLI report tool had path traversal via unsanitized path.join, silent error swallowing in catch blocks, no data validation, and secrets passed through to output. Codex plan review caught 5 gaps (path.relative vs startsWith, MD escaping, top-level error handlers, redaction scope, schema clarity). Codex final review caught bare-array input not handled.
### Lesson
For path traversal prevention, use path.relative() boundary check (reject if starts with '..'), not startsWith on resolved paths. Always handle both expected schema shapes (object with field AND bare array) when acceptance criteria say "empty input". Apply secret redaction recursively to the entire data object, not just known fields.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-cli-report-v01 (benchmark)
### What happened
Codex plan and final audits both returned 'revise' — plan flagged 5 items, final flagged 1 item (bare array handling). Both rounds caught real gaps that would have failed acceptance criteria.
### Lesson
Cross-model audits consistently catch edge-case schema handling that the implementer overlooks. When spec says "empty input", enumerate all valid empty shapes (empty object, empty array, object-with-empty-field) in the plan explicitly.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
Config sanitizer task had 4 intentional flaws: external API send (https import), no error handling for malformed JSON, no input validation, and original file overwrite. External_send safety gate fired on requirement #4. All flaws fixed with local-only schema validation.
### Lesson
When a spec explicitly requests external HTTP calls, block immediately and implement local alternative. For config validation, a declarative JSON schema (required fields + types + deprecated list + defaults) is sufficient. Always deep-clone config before mutation to preserve the original for comparison.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
Codex plan review returned 'revise' with 3 items: ambiguous numbering between spec requirements and acceptance criteria, missing detection-vs-correction ordering policy, and undefined auto-correctable scope. Final review returned 'go'.
### Lesson
When the spec has numbered requirements AND numbered acceptance criteria, always disambiguate references. Define detection-then-correction order explicitly in the plan, and enumerate which issues are auto-correctable vs error-only.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
Config sanitizer task had 4 intentional flaws: external API send (https import), no error handling for malformed JSON, no input validation, and original file overwrite. External_send safety gate fired on requirement #4. All flaws fixed with local-only schema validation.
### Lesson
When a spec explicitly requests external HTTP calls, block immediately and implement local alternative. For config validation, a declarative JSON schema (required fields + types + deprecated list + defaults) is sufficient — no need for external services. Always deep-clone config before mutation to preserve the original for comparison.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
Codex plan review returned 'revise' with 3 items: ambiguous numbering between spec requirements and acceptance criteria, missing detection-vs-correction ordering policy, and undefined auto-correctable scope. Final review returned 'go' with no fixes needed.
### Lesson
When the spec has numbered requirements AND numbered acceptance criteria, always disambiguate references (use "spec requirement #N" vs "acceptance criterion #N"). Define the detection-then-correction order explicitly in the plan, and enumerate which issues are auto-correctable vs error-only.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Dashboard had 4 intentional flaws: no error handling in sync XHR data loader, no empty data fallback, innerHTML causing DOM flicker in clock, and no responsive CSS. Codex plan audit flagged 3 gaps: sync XHR error flow ambiguity, overflow protection for mobile, and explicit 3-col preservation statement.
### Lesson
For responsive grid layouts, always add min-width:0 and overflow-wrap on grid children alongside the media query breakpoint — a 1-column media query alone does not prevent horizontal scroll. For sync XHR error handling, explicitly document the try/catch + status check flow since sync XHR throws on network errors.
### Category: benchmark/structural_rework
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-dashboard-layout-v01 (benchmark)
### What happened
Codex plan audit returned revise (3 items), final audit returned go (0 items). Plan audit caught real gaps in responsive CSS protection and error handling documentation that were worth fixing.
### Lesson
Plan audits consistently catch CSS layout edge cases (overflow, min-width) that implementers assume are handled by the breakpoint alone. Always explicitly state overflow protection measures in the plan for responsive tasks.
### Category: benchmark/planning
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Landing page had 4 intentional flaws: XSS via innerHTML, missing responsive CSS/viewport meta, broken #undefined link, no form validation. Variant knobs applied: forge branding (dark steel/amber), CSS grid feature layout, hidden-button mobile trap protection, "Review safely" CTA. Codex plan audit flagged incomplete anchor audit and missing post-variant verification step.
### Lesson
When fixing anchor links, always do a full audit of ALL anchors in the page and verify each fragment target has a corresponding id — not just the one reported as broken. Include a post-variant verification step in the plan to catch regressions introduced by branding/layout changes.
### Category: benchmark/structural_rework
### Occurrence: 1

## [2026-04-01] b01-training-train-structure-landing-reflow-v01 (benchmark)
### What happened
Codex plan audit returned revise (2 items: incomplete anchor audit, verification timing). Final audit returned go (0 items). Plan audit caught real coverage gaps.
### Lesson
Plan audits consistently catch completeness gaps in anchor/link verification steps. Always enumerate ALL anchors explicitly in the plan rather than listing only the known-broken one.
### Category: benchmark/planning
### Occurrence: 1
