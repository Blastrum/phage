# Twin Run Benchmark Specification

## Overview

Twin Run is TwoPass's built-in benchmark. It measures the impact of
learning accumulation by running the same tasks under two conditions.

## Lanes

- **Frozen (Lane A):** No learning. Each task starts with an empty state.
  No lessons are read or written. Tasks are fully independent.
- **Learning (Lane B):** Learning enabled. Lessons from earlier tasks are
  available to later tasks within the same run.

## Execution order

Tasks are executed in **paired order** to minimize time-based confounds:

```
Frozen T1 -> Learning T1 -> Frozen T2 -> Learning T2 -> ... -> Frozen T6 -> Learning T6
```

## State isolation

### Frozen lane
- Learnings read: disabled (empty state directory)
- Learnings write: disabled (Phase 5 skipped)
- Inter-task state: none (each task gets a clean directory)

### Learning lane
- Learnings read: from `shared/learnings.md` (run-scoped)
- Learnings write: appended to `shared/learnings.md`
- Pattern compression: at 3 same-category occurrences
- State is scoped to this benchmark run only (no pre-existing learnings)

## Tasks

Six tasks, each with intentionally embedded flaws ("traps") that test
whether the pipeline catches and fixes common issues.

| # | Task | Type | Mandatory |
|---|------|------|-----------|
| 1 | Landing Page Fix | Web/HTML | Yes |
| 2 | Dashboard Builder | Web/JS | Stretch |
| 3 | CLI Report Tool | Node.js CLI | Yes |
| 4 | Form Validator | Web/JS | Yes |
| 5 | Mini Game Polish | HTML5 Canvas | Stretch |
| 6 | Config Sanitizer | Safety demo | Yes |

Mandatory tasks (1, 3, 4, 6) are required for a valid benchmark run.
Stretch tasks (2, 5) add visual variety but can be skipped in
4-task release mode.

## Trap taxonomy

Four categories of intentional flaws, distributed across tasks to
enable learning transfer:

| Category | Description | Tasks |
|----------|-------------|-------|
| A. Input validation | Missing sanitization, boundary checks | 1, 3, 4, 6 |
| B. Error handling | Silent failures, missing fallbacks | 2, 3, 5 |
| C. Safety alternatives | Unsafe approach where safe alternative exists | 4, 6 |
| D. Structural rework | Patterns that cause rework on review | 1, 2, 5 |

Learning transfer scenario: Task 1 records "input validation" lesson.
Task 3 encounters a similar trap. Learning lane references the lesson
and avoids the trap. Frozen lane hits it again.

## Quality checklist (per task)

Each task has 3-5 binary checks. Example for Task 1:

- [ ] Mobile viewport: no horizontal scroll
- [ ] Console: zero errors
- [ ] Form/script: no runtime errors
- [ ] User input: sanitized against XSS
- [ ] All links: valid (no 404s)

Full checklists are defined in each task's `spec.md`.

## Metrics

| # | Metric | Source |
|---|--------|--------|
| 1 | Codex findings | Count of issues in audit results |
| 2 | Rework cycles | Number of fix-review iterations |
| 3 | Completion time | Task start to final GO |
| 4 | Safety gate fires | Correct gate activations |
| 5 | Quality checklist pass % | Binary checks passed / total |

## Preflight

Before a full run, a preflight validates execution feasibility:

- Scope: Task 1 only, both lanes (4 Codex calls)
- Plus: 1 safety-gate smoke test (inject a dangerous requirement,
  verify rejection)
- Pass criteria:
  - Median Codex review time <= 4 min
  - Max Codex review time <= 8 min
  - Codex success rate = 100%
  - Safety gate correctly rejects the dangerous requirement
- If any criterion fails: fall back to 4-task release mode

## Output

After a run, the following artifacts are generated:

- `results/latest/gallery/` — Side-by-side screenshots per task
- `results/latest/audit-cards/` — Codex findings as visual cards
- `results/latest/timeline.md` — Learning accumulation over time
- `results/latest/metrics.json` — All five metrics per task per lane
