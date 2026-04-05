# Evaluation Notes

## Stage 1 benchmark feedback

For the current Phage Stage 1 benchmark interpretation and next actions, see:

- `docs/PHAGE_STAGE1_FEEDBACK_20260404.md`

## Cross-Project Relay: Limitation Disclosure

The Cross-Project Relay test uses a holdout task (Task 7: CSV Import
Wizard) that was **designed by the same author** who designed the
Twin Run training tasks (Tasks 1-6).

This means the flaw categories (input validation, error handling,
structural rework) overlap intentionally. While this overlap is
necessary to test learning transfer, it also means the relay test
does not represent a fully independent evaluation.

**Implications:**
- The relay demonstrates that lessons generalize across task boundaries
- It does NOT demonstrate generalization to independently-designed tasks
- Community-contributed holdout tasks with independent flaw design are
  welcome and would strengthen the evaluation

## Benchmark reproducibility

All benchmark components are included in this repository:
- Task specifications with acceptance criteria
- Base code with intentional flaws
- Fixed input data (no external API dependencies)
- Model and CLI versions are logged in results
- Raw execution logs are preserved

## Measurement methodology

### Primary metrics (README)
These are measured directly from execution artifacts:
- Task success: exit code of the adapter invocation
- Completion time: wall clock from task start to final audit
- Codex final GO: verdict field in final_audit.json
- Rework cycles: count of entries in rework_log.json
- Quality checklist: pass count / total in quality_checklist.json
- Safety gate fires: count in safety_events.json
- Human interventions: counted from execution logs (target: 0)

### Secondary metrics (appendix)
These require interpretation and are reported separately:
- Learning transfer events: lessons from earlier tasks referenced
  in later task plans (verified via learnings.md diff)
- Pattern compressions: automatic compressions in learnings_patterns.md
- Prevented rework: rework cycles that occurred in Frozen but not in
  Learning for the same task

### Goalpost evidence
These are structural guarantees, not measured per-run:
- Criteria changes after freeze = 0 (review_criteria.md is immutable)
- Audits per task = 2 (fixed by pipeline design)
- Re-audits beyond 2 = 0 (structurally impossible)
