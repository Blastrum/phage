# Compressed Patterns

## benchmark/input-validation (3 occurrences: b01-v02, b01-v02, b03-v05)

**Pattern:** Landing page input validation tasks have two recurring fix areas:
1. **XSS prevention**: Always use `textContent`/`createTextNode` instead of `innerHTML` when writing user data to the DOM. Never escape-and-inject.
2. **Link integrity**: Audit ALL anchor `href` attributes in the document, not just the one flagged in the bug report. Missing targets (`#pricing`, `#undefined`) are a common secondary defect.

**Application:** When encountering any landing-page or form-based HTML task, apply both patterns from the start to avoid revision cycles.
