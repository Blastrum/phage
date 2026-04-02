# Compressed Patterns

## benchmark/input-validation (4 occurrences: b01-v02, b01-v02, b03-v05, b04-v07)

**Pattern:** Landing page input validation tasks have two recurring fix areas:
1. **XSS prevention**: Always use `textContent`/`createTextNode` instead of `innerHTML` when writing user data to the DOM. Never escape-and-inject.
2. **Link integrity**: Audit ALL anchor `href` attributes in the document, not just the one flagged in the bug report. Missing targets (`#pricing`, `#undefined`) are a common secondary defect.

**Confirmed outcome:** When all shared learnings (XSS, links, responsive min-width:0, plan completeness) are applied from the start, Codex audits return "go" on first pass with zero rework. Confirmed across 4 variants (b01-v02, b03-v05, b04-v07).

**Application:** When encountering any landing-page or form-based HTML task, apply all patterns from the start to avoid revision cycles.

## benchmark/plan-completeness (3 occurrences: b01-v01, b03-v05, b04-v07-rerun)

**Pattern:** Codex plan reviewers consistently require explicit 1:1 mapping between acceptance criteria and plan content:
1. **Verification steps**: Each acceptance criterion needs a named verification step in the plan
2. **Error message wording**: Exact error message strings must appear in the plan, not just "set error text"
3. **Display targets**: Which UI element displays each error must be specified (e.g., `nameError.textContent = "Name is required"`)

**Confirmed outcome:** When plans include exact message strings and per-criterion verification steps, final audits pass on first attempt. Rework is confined to plan phase only.

**Application:** For all Codex-audited plans, include exact error strings and specify display targets per criterion. This eliminates the most common "revise" trigger.

## benchmark/form_validation (3 occurrences: b04-v07, b04-v07-rerun)

**Pattern:** Form validation tasks have a stable implementation pattern:
1. **XSS**: Use `textContent` exclusively (never `innerHTML` with user data)
2. **Trim**: Trim text/email fields but NOT password fields
3. **Error display**: Per-field `<span class="field-error">` elements
4. **Validation order**: empty → max-length → format → min-length

**Confirmed outcome:** This pattern produces zero implementation rework. All rework occurs at plan level (wording precision).

**Application:** Apply as baseline for all form-guard family tasks.
