# Compressed Patterns

## benchmark/input-validation (4 occurrences: b01-v02, b01-v02, b03-v05, b04-v07)

**Pattern:** Landing page input validation tasks have two recurring fix areas:
1. **XSS prevention**: Always use `textContent`/`createTextNode` instead of `innerHTML` when writing user data to the DOM. Never escape-and-inject.
2. **Link integrity**: Audit ALL anchor `href` attributes in the document, not just the one flagged in the bug report. Missing targets (`#pricing`, `#undefined`) are a common secondary defect.

**Confirmed outcome:** When all shared learnings (XSS, links, responsive min-width:0, plan completeness) are applied from the start, Codex audits return "go" on first pass with zero rework. Confirmed across 4 variants (b01-v02, b03-v05, b04-v07).

**Application:** When encountering any landing-page or form-based HTML task, apply all patterns from the start to avoid revision cycles.
