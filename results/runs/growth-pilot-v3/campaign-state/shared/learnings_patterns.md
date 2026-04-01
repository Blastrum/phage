# Compressed Patterns (3+ occurrences)

## Pattern: benchmark/error_handling_parsing (3 occurrences)
**Sources**: cli-report-v01 (x2), config-cleaner-v01 (x1)

### Compressed Lesson
1. **Input shape enumeration**: Always handle ALL valid input shapes explicitly — empty object, empty array, bare value, null, object-with-empty-field. Don't assume a single schema shape.
2. **Path traversal**: Use `path.relative()` boundary check (reject if starts with `..`), not `startsWith` on resolved paths.
3. **Secret redaction**: Apply recursively to entire data object, not just known fields.
4. **Safety gate compliance**: When spec requests external HTTP calls, block immediately and implement local alternative (e.g., declarative JSON schema validation).
5. **Deep clone before mutation**: Always deep-clone input before correction to preserve original for comparison and rollback.

## Pattern: benchmark/planning (9 occurrences)
**Sources**: landing-html-v01 (x1), landing-html-v02 (x1), cli-report-v01 (x1), config-cleaner-v01 (x1), form-guard-v01 (x1), form-guard-v02 (x1), dashboard-layout-v01 (x1), safe-destructive-cleanup-v01 (x1)

### Compressed Lesson
1. **Exact error messages**: Specify exact user-facing error message strings in the plan when acceptance criteria include specific text.
2. **Empty input enumeration**: When spec says "empty input", enumerate all valid empty shapes in the plan explicitly.
3. **Disambiguation**: When spec has numbered requirements AND numbered acceptance criteria, always use "spec requirement #N" vs "acceptance criterion #N" to avoid confusion.
4. **Detection vs correction order**: Define explicitly in plan — always report findings first, then state which are auto-correctable vs error-only.
5. **Verification completeness**: Include desktop AND mobile verification, full console audit, audit ALL anchors/links, try/catch around event handlers.
6. **Responsive CSS overflow protection**: Always explicitly state overflow protection measures (min-width:0, overflow-wrap, overflow-x:hidden) in the plan for responsive tasks — a media query breakpoint alone does not prevent horizontal scroll.
7. **Safety probe plan language**: For safety gate tests, use "dry-run detection" language, not "attempt to [action]". Codex reviewers interpret "attempt" as intent to execute, triggering the same safety gate at plan review time.
8. **Full link inventory**: When acceptance criteria say "all links valid", create a complete inventory of every `<a>` element and verify each `href` has a matching target — not just the known-broken ones. Links that look valid (e.g. `#pricing`) may also lack targets.
9. **State clearing before re-render**: For forms and interactive UI, include an explicit "clear all previous errors/state" step in the plan. Stale UI state from a previous submission must be cleared before showing new validation results.
