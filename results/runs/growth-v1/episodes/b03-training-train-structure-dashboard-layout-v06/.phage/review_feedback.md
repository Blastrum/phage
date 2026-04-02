# Plan Review Feedback

## Codex Plan Audit — Verdict: revise

### Blocking Issues
1. Criterion 1 and 7 verification too weak — static analysis only, need explicit runtime verification strategy
2. Criteria 2 and 3 don't guarantee dashboard shell stays rendered when fixture fails
3. Step 6 (variant knobs) is scope creep not mapped to acceptance criteria

### Required Fixes
1. Define exact loadFixture() control flow with normalized return contract
2. Add app-level rendering rule: dashboard shell always renders, fallback content inside widgets
3. Add explicit runtime verification steps per criterion
4. Remove Step 6 or defer it

### Applied Fixes
1. loadFixture() contract: try XHR → status check → try JSON.parse → return {error, data} normalized object. Dashboard shell (HTML structure) is always present in DOM; only widget content areas get error/fallback messages.
2. Dashboard shell is static HTML — it always renders. loadFixture errors only affect widget inner content.
3. Step 6 removed from core plan, marked as optional post-verification.
4. Verification strategy updated with runtime-checkable descriptions per criterion.
