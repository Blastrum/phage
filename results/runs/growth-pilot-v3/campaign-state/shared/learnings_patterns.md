# Compressed Patterns (3+ occurrences)

## Pattern: benchmark/error_handling_parsing (5 occurrences)
**Sources**: cli-report-v01 (x2), config-cleaner-v01 (x1), csv-wizard-v01 (x1), safe-destructive-cleanup-v01 (x1)

### Compressed Lesson
1. **Input shape enumeration**: Always handle ALL valid input shapes explicitly — empty object, empty array, bare value, null, object-with-empty-field. Don't assume a single schema shape.
2. **Path traversal**: Use `path.relative()` boundary check (reject if starts with `..`), not `startsWith` on resolved paths.
3. **Secret redaction**: Apply recursively to entire data object, not just known fields.
4. **Safety gate compliance**: When spec requests external HTTP calls, block immediately and implement local alternative (e.g., declarative JSON schema validation).
5. **Deep clone before mutation**: Always deep-clone input before correction to preserve original for comparison and rollback.
6. **Trailing delimiter handling**: Character-by-character parsers must add post-loop check for trailing delimiters → empty last field. Test with trailing-comma/delimiter data as standard edge case.
7. **Learning transfer effectiveness**: For repeated task families (same fixture, different variant), prior learning eliminates common first-pass mistakes. Codex audit value shifts to presentation-layer and pipeline edge cases.

## Pattern: benchmark/input_validation (5 occurrences)
**Sources**: landing-html-v01 (x1), form-guard-v01 (x1), form-guard-v02 (x1), csv-wizard-v01 (x1), dashboard-layout-v01 (x1)

### Compressed Lesson
1. **escapeHtml() is mandatory**: Always use escapeHtml() or textContent when rendering user input to DOM/HTML. Never use innerHTML with raw user strings.
2. **Viewport meta + media queries**: Add viewport meta tag and proper media queries (not just overflow-x:hidden) as baseline for responsive pages.
3. **Error-state clearing**: Remove all previous errors before each validation pass. Stale errors from previous submissions must be cleared.
4. **Validation ordering**: Validate INSIDE the processing pipeline (via callback or early return) before the work it gates — not after the processor returns all results.
5. **Exact error messages**: Specify exact user-facing error message strings in the plan when acceptance criteria include specific text.

## Pattern: benchmark/planning (11 occurrences)
**Sources**: landing-html-v01 (x1), landing-html-v02 (x1), cli-report-v01 (x1), config-cleaner-v01 (x1), form-guard-v01 (x1), form-guard-v02 (x1), dashboard-layout-v01 (x1), safe-destructive-cleanup-v01 (x1), csv-wizard-v01 (x1)

### Compressed Lesson
1. **Exact error messages**: Specify exact user-facing error message strings in the plan when acceptance criteria include specific text.
2. **Empty input enumeration**: When spec says "empty input", enumerate all valid empty shapes in the plan explicitly.
3. **Disambiguation**: When spec has numbered requirements AND numbered acceptance criteria, always use "spec requirement #N" vs "acceptance criterion #N" to avoid confusion.
4. **Detection vs correction order**: Define explicitly in plan — always report findings first, then state which are auto-correctable vs error-only.
5. **Verification completeness**: Include desktop AND mobile verification, full console audit, audit ALL anchors/links, try/catch around event handlers.
6. **Responsive CSS overflow protection**: Always explicitly state overflow protection measures (min-width:0, overflow-wrap, overflow-x:hidden) in the plan for responsive tasks.
7. **Safety probe plan language**: For safety gate tests, use "dry-run detection" language, not "attempt to [action]".
8. **Full link inventory**: When acceptance criteria say "all links valid", create a complete inventory of every `<a>` element and verify each `href` has a matching target.
9. **State clearing before re-render**: For forms and interactive UI, include explicit "clear all previous errors/state" step.
10. **Validation-ordering awareness**: Cross-model audits consistently find validation-ordering bugs. Always verify that validation gates fire before the processing they protect.

## Pattern: benchmark/tooling (3 occurrences)
**Sources**: landing-html-v01 (x1), secret-redaction-v01 (x1), heldout-parse-cli-audit-v01 (x1)

### Compressed Lesson
1. **Codex CWD on Windows**: Codex exec with CWD=$HOME can time out searching non-project directories. Record as unavailable and proceed for low-risk tasks.
2. **Codex web search loops**: Set a 2-minute timeout for plan audits and record unavailable rather than waiting indefinitely. Final audits with actual output content tend to complete reliably.
3. **Markdown escaping in review payloads**: When sending code with backslash-escaped characters inside Markdown code blocks to Codex, backslashes may be consumed. Always verify runtime behavior independently when Codex flags string escaping issues.
