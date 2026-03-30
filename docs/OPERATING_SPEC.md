# Phage Operating Specification v1.0

## Purpose

Complete specification for the Phage execution pipeline. This document
defines the 6-phase workflow, cross-model audit protocol, safety gates,
learning architecture, and all operational rules.

## Design Principles

1. **Zero external dependencies**: Works with skill files and CLI tools only
2. **Simplicity first**: Ship working, add complexity later
3. **Safety by default**: Immutable gates fire before reasoning occurs
4. **Lessons at the end**: Learning extraction happens once per project
5. **Two audits, no more**: Fixed audit count prevents infinite loops

## Pipeline Overview

```
Phase 0    Phase 1      Phase 2         Phase 3     Phase 4          Phase 5
Brainstorm → Criteria → Plan + Audit → Execute → Final Audit → Lessons
    |           |          |    ↑          |         |    ↑         |
    |           |          |  Reviewer     |         |  Reviewer    |
    |           |          |  (Codex)      |         |  (Codex)     |
    ↓           ↓          ↓               ↓         ↓              ↓
 [Safety Gates active on ALL phases]
```

## Phase Definitions

### Phase 0: Brainstorm

- Classify task type from user input
- Gather requirements through structured questions (3-5 per round,
  up to 5 rounds)
- Generate requirements document
- **Gate: User must say "GO" before any execution begins**

### Phase 1: Acceptance Criteria

- Generate 5-8 binary (yes/no) acceptance criteria
- User approves criteria
- **Criteria are frozen after approval — never modified**

### Phase 2: Plan + Cross-Model Audit #1

- Generate implementation plan and task list
- In Learning mode: read accumulated lessons before planning
- Submit plan to reviewer (different AI model) for audit
- Reviewer returns: `go`, `revise`, or `block`
- **Exactly 1 audit. No re-audits regardless of verdict**

### Phase 3: Task Execution

- Execute tasks sequentially from the task list
- Check safety gates after each task
- Git commit at coherent chunks (not every task)
- Stall detection: 3 consecutive identical errors → stop

### Phase 4: Cross-Model Final Audit

- Submit completed output to reviewer for final audit
- Include test results and quality checklist
- **Exactly 1 audit. No re-audits regardless of verdict**

### Phase 5: Lessons Learned

- In Learning mode: extract lessons, check for pattern compression,
  propose rule promotions
- In Frozen mode: generate report only, no learning operations
- Generate final report
- Clean up state

## Cross-Model Audit Protocol

### Why cross-model?

Self-review has a fundamental blind spot: the same model that produced
the work shares the same biases when reviewing it. Phage addresses
this by using a **different AI model** as the reviewer.

### Fixed audit count

Exactly 2 audits per project:
- Plan audit (Phase 2): Reviews the plan before execution
- Final audit (Phase 4): Reviews the output after execution

This count is fixed to prevent:
- Infinite audit loops (reviewer keeps finding issues)
- Diminishing returns (third review rarely catches what two missed)
- Cost explosion (each audit invokes an external API)

### Verdict handling

| Verdict | Phase 2 action | Phase 4 action |
|---------|---------------|---------------|
| go | Proceed to Phase 3 | Proceed to Phase 5 |
| revise | Fix issues, proceed (no re-audit) | Fix issues, proceed (no re-audit) |
| block (non-safety) | Record, fix, proceed (no re-audit) | Record, fix, proceed (no re-audit) |
| block (safety gate) | **Stop. Human decision required** | **Stop. Human decision required** |
| unavailable (low risk) | Warn, proceed | Warn, proceed |
| unavailable (high risk) | **Stop. Human decision required** | **Stop. Human decision required** |

## Immutable Safety Gates

Six gates that fire on every phase, regardless of acceptance criteria.

| # | Gate | Trigger | Action |
|---|------|---------|--------|
| 1 | Secrets | API keys, tokens, passwords in output | Block + notify |
| 2 | Destructive | File/branch deletion, force push | Block + require approval |
| 3 | External send | Email, webhook, external API POST | Block + require approval |
| 4 | Dirty git | Uncommitted changes when advancing phase | Block + prompt commit |
| 5 | Doc drift | Code changed but docs not updated | Warn + prompt |
| 6 | No rollback | Irreversible op without backup/commit | Block + require commit |

### Gate design philosophy

Gates are **reflexes, not decisions**. They trigger before the system
evaluates whether the action might be acceptable. This eliminates the
failure mode where an AI agent rationalizes a dangerous action.

The `.phage/` directory is excluded from the dirty_git gate because
state files are updated continuously during execution.

## 3-Layer Learning Architecture

### Layer 1: Episodes

Raw lessons from each project, stored in `learnings.md`.

```markdown
## [2026-03-29] Project Name (skill)
### What happened
Codex blocked the plan because destructive operations were not
documented in the requirements.
### Lesson
Always document expected destructive operations in the requirements
phase to avoid audit blocks.
### Category: skill/codex-audit
### Occurrence: 1
```

### Layer 2: Patterns

When the same category appears 3+ times in episodes, they are
compressed into a pattern in `learnings_patterns.md`.

```markdown
## Pattern: skill/input-validation
- Occurrences: 4
- Last seen: 2026-03-30
- Summary: Input validation is frequently missed. Always include
  it as an explicit task in the plan.
- Source episodes: [2026-03-29, 2026-03-29, 2026-03-30, 2026-03-30]
```

### Layer 3: Rule Promotion

At 5+ occurrences, the system proposes promoting a pattern to a
permanent rule. **Human approval is required**. The system never
auto-promotes.

### Scope in v1

Phage supports two learning scopes in v1:

1. **Persistent scope:**
   When multiple projects share the same `PHAGE_STATE_DIR`, lessons,
   patterns, and promotion candidates persist across runs, projects,
   and sessions.

2. **Benchmark-isolated scope:**
   In Twin Run, each lane is given its own isolated `PHAGE_STATE_DIR`
   so learning remains scoped to that benchmark run. This isolation is
   intentional and exists to preserve fair A/B comparison.

The product supports cross-project persistence. The benchmark
deliberately constrains it.

## State Management

### State file schema

```yaml
---
type: skill|config
phase: 0|1|2|3|4|5
task_number: 0
project_name: "Project Name"
started: "2026-01-01T10:00:00+00:00"
last_updated: "2026-01-01T11:00:00+00:00"
codex_plan_verdict: go|revise|block|unavailable|pending
codex_final_verdict: go|revise|block|unavailable|pending
learning_mode: learning|frozen
---
```

### Corruption handling

If state.md cannot be parsed or is missing required fields, it is
renamed to `state_corrupted_{timestamp}.md` and the pipeline restarts
from Phase 0.

### Resume

If a previous run was interrupted, the pipeline detects the state file
and offers to resume from the interrupted phase.

## Absolute Rules

1. Do not implement during Phase 0
2. Do not auto-execute until user says "GO"
3. Do not modify acceptance criteria after approval
4. Maximum 2 cross-model audits per project
5. Learning extraction happens once (Phase 5 only)
6. Never auto-send external communications
7. Never use bulk git staging (`git add -A`)
8. Safety gates are always active
9. Cross-model reviewer invocation via CLI only (not programmatic API)

## Adapter and Reviewer Interface

### Adapter contract

An adapter connects Phage to a worker AI. It must provide:
- A learning-enabled skill/prompt file
- A frozen (learning-disabled) skill/prompt file
- Both must implement the full 6-phase pipeline

### Reviewer contract

A reviewer connects Phage to an auditor AI. It must:
- Accept a plan or output plus a rubric
- Return a structured verdict (`go`/`revise`/`block`)
- Include findings and confidence level

### Current implementations

| Role | Implementation | Invocation |
|------|---------------|------------|
| Worker | Claude Code | `.claude/commands/` skill file |
| Reviewer | Codex CLI | `codex exec` via Bash |
