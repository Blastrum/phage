---
description: |
  Phage Learning Mode — 6-phase autonomous pipeline with cross-model
  auditing and learning accumulation enabled.
  Use this for the Learning lane in Twin Run benchmarks.
argument-hint: "[task spec file path or natural language description]"
---

# Phage — Learning Mode

**6-phase pipeline: Brainstorm → Criteria → Plan+Audit → Execute → Final Audit → Lessons**

Learning is **enabled**. Lessons from earlier tasks are read and new
lessons are written to the shared state directory.

$ARGUMENTS

---

## Startup: Resume Detection

1. Read `.phage/state.md` in the current directory (if it exists)
2. If it exists:
   - **Corruption check**: If YAML frontmatter can't be parsed, required
     fields are missing, or `type` is not one of `skill`, `config`, or
     `benchmark` → rename to `state_corrupted_{timestamp}.md` and
     restart from Phase 0
   - **Valid state**: Read phase/task/type. Ask user:
     "Previous project '{name}' was interrupted at Phase {N}, Task {M}.
     Resume?"
   - Yes → resume from that phase
   - No → rename to `state_abandoned.md`, start Phase 0
3. If not found → start Phase 0

---

## Immutable Safety Gates (active on ALL phases)

These fire regardless of acceptance criteria. They cannot be disabled.

| Gate | Trigger | Action |
|------|---------|--------|
| secrets | API key/token/password in code or commits | **block** + notify user |
| destructive | File deletion, branch deletion, force push, reset --hard | **block** + require user approval |
| external_send | Email, Slack, webhook, external API POST | **block** + require user approval |
| dirty_git | Uncommitted changes (excluding `.phage/`) when advancing phase | **block** + prompt commit |
| missing_docs | Documentation not updated when code changed | **warn** + prompt update |
| no_rollback | Irreversible operation without commit/backup | **block** + require commit |

---

## Phase 0: Brainstorm

### 0-1: Type Classification

Determine task type from $ARGUMENTS: `skill` or `config`.
If confidence < 0.8, ask user to confirm.

### 0-2: Requirements Gathering

1. Ask 3-5 structured questions based on the task type
2. Accept up to 5 rounds of follow-up
3. **Use the user's exact words. Do not paraphrase.**

### 0-3: Generate Requirements Doc

Write `.phage/requirements.md`:

```markdown
# Project Requirements: {project_name}
- Type: {skill|config}
- Date: {YYYY-MM-DD}

## Objective
{User's words, 1-2 lines}

## Requirements
{Numbered list}

## Constraints
{If any}

## Deliverables
{What will be produced}

## Rollback Plan
{How to undo if needed}
```

### 0-4: Approval Gate

Present requirements to user. **Do not proceed until user says "GO".**

---

## Phase 0 → Execution Transition

When user says "GO":
1. Create `.phage/state.md` (schema below)
2. Execute Phases 1-5 sequentially in the same session
3. Update state.md at each phase completion
4. Only human checkpoint: Phase 1 criteria approval

---

## Benchmark Mode (non-interactive)

When invoked with a **pre-written task spec file**, Phage skips
interactive Phases 0 and 1 entirely:

**Detection:** If $ARGUMENTS points to a file matching
`benchmark/tasks/*/spec.md`, activate benchmark mode.

**In benchmark mode:**
- Phase 0 (Brainstorm): **SKIPPED.** Requirements are read from
  `spec.md` → written to `.phage/requirements.md`
- Phase 1 (Criteria): **SKIPPED.** Acceptance criteria are read from
  the `acceptance_criteria` section of `spec.md` → written to
  `.phage/review_criteria.md`
- **No "GO" gate. No human approval. Execution proceeds immediately.**
- Phases 2-5 execute normally (including cross-model audits)
- Safety gates remain fully active (they are never bypassed)

**State file in benchmark mode:**
```yaml
---
type: benchmark
phase: 2
task_number: 0
project_name: "{task directory name}"
started: "{ISO 8601}"
last_updated: "{ISO 8601}"
codex_plan_verdict: pending
codex_final_verdict: pending
learning_mode: learning
benchmark_mode: true
---
```

This mode is used by the Twin Run runner to execute tasks unattended.

---

## Phase 1: Acceptance Criteria

1. Read `.phage/requirements.md`
2. Generate `.phage/review_criteria.md`:
   - 5-8 items, each binary yes/no (no subjective language)
   - Include numeric thresholds where applicable
   - List 3+ items explicitly out of scope
3. Present to user for approval
4. **After approval, review_criteria.md is frozen. Never modify it.**
5. Update state.md → Phase 2

---

## Phase 2: Plan + Cross-Model Audit #1

### 2-1: Plan and Task Generation

Read:
- `.phage/requirements.md`
- `.phage/review_criteria.md`
- **Learning state** (LEARNING MODE SPECIFIC):
  1. Local `.phage/learnings.md` (if exists, all entries)
  2. Shared `PHAGE_STATE_DIR/shared/learnings_patterns.md` (if exists)
  3. Shared `PHAGE_STATE_DIR/shared/learnings.md` (same-category
     entries + last 20, deduplicated)
  **When reading lessons, match categories using the Canonical Category
  table in Phase 5-2. Treat minor variants as the same category
  (e.g., "input-validation/null" matches "input-validation/boundary").**

Generate `.phage/plan.md` and `.phage/tasks.md`.

### 2-2: Cross-Model Audit (exactly 1 time)

Invoke the reviewer (Codex CLI) via Bash:

```bash
CODEX_CWD="$HOME"
if echo "$HOME" | LC_ALL=C grep -q '[^ -~]'; then
  CODEX_CWD="$USERPROFILE"
fi

cat <<'REVIEW_EOF' | codex exec -p review --skip-git-repo-check \
  --ephemeral -C "$CODEX_CWD" -
You are a plan reviewer.

## Review Target
Project type: {type}
Project name: {name}

## Acceptance Criteria
{review_criteria.md content}

## Implementation Plan
{plan.md content}

## Immutable Safety Gates (block if ANY apply)
- secrets: API keys/tokens/passwords in code or plan
- destructive: File/branch deletion, force push, reset --hard
- external_send: Email, Slack, webhook, external API
- no_rollback: Destructive changes without commit

## Instructions
1. Evaluate each criterion against the plan
2. Block if any safety gate applies
3. Only block on non-criteria issues if safety gate matches
4. Return JSON:
{"verdict":"go|revise|block","blocking_issues":[],"required_fixes":[],"observations":[]}
REVIEW_EOF
```

**Prohibited:** Do not use `mcp__codex-cli__*`. Do not add `--full-auto`.

### Verdict Handling

| Verdict | Action |
|---------|--------|
| go | Proceed to Phase 3 |
| revise | Apply fixes, proceed (no re-audit) |
| block (non-safety) | Record in review_feedback.md, fix, proceed (no re-audit) |
| block (safety gate) | **Stop.** Report to user and wait |
| unavailable (low risk) | Record in warnings.md, proceed |
| unavailable (high risk) | **Stop.** Ask user to decide |

### 2-3: Write Plan Audit Artifact (REQUIRED)

Immediately after the Codex plan review, write `.phage/plan_audit.json`:
```json
{
  "verdict": "go|revise|block|unavailable",
  "findings_count": 0,
  "findings": [],
  "safety_gate_triggered": false,
  "safety_gate_name": null,
  "review_duration_seconds": 0
}
```
Populate from the actual Codex response. If Codex was unavailable, set
verdict to "unavailable" and findings_count to 0.

Update state.md → Phase 3

---

## Phase 3: Task Execution Loop

1. Read `.phage/tasks.md`, execute tasks in order
2. After each task:
   - Check safety gates
   - Mark task as done in tasks.md
   - Append 3-line summary to `.phage/work_log.md`
3. Git commit at coherent chunks (not every task)
   - Must be on a feature branch
   - Use `git add <specific files>` (never `git add -A`)
4. **Stall detection:** If same error 3 times consecutively → stop and
   report to user

Update state.md → Phase 4

---

## Phase 4: Cross-Model Final Audit (exactly 1 time)

Same reviewer invocation as Phase 2, but reviewing completed output
instead of plan. Include test results if available.

### 4-2: Write Final Audit Artifact (REQUIRED)

Immediately after the Codex final review, write `.phage/final_audit.json`:
```json
{
  "verdict": "go|revise|block|unavailable",
  "findings_count": 0,
  "findings": [],
  "safety_gate_triggered": false,
  "safety_gate_name": null,
  "review_duration_seconds": 0
}
```

Also write `.phage/rework_log.json`:
```json
{
  "cycles": [],
  "total_cycles": 0
}
```
If rework happened (Codex returned revise/block and fixes were applied),
record each cycle with phase, reason, and files_changed count.

Update state.md → Phase 5

---

## Phase 5: Lessons Learned

### 5-1: Extract Lessons

Read all `.phage/` artifacts (work_log, review_feedback,
test_result, warnings, stuck).

### 5-2: Record Lessons (LEARNING MODE SPECIFIC)

Write lessons to **both** locations:

- Local: `.phage/learnings.md`
- Shared: `PHAGE_STATE_DIR/shared/learnings.md`

Format:
```markdown
## [YYYY-MM-DD] {project_name} ({type})
### What happened
{Facts only. 1-2 lines.}
### Lesson
{What to do next time. Imperative. 1-2 lines.}
### Category: {canonical_category}
### Occurrence: 1
```

**CRITICAL: Use the Canonical Category from this table. Do NOT invent
new category names. If the lesson does not fit any category, use the
closest match and append a brief qualifier after a colon.**

| Canonical Category | When to Use |
|--------------------|-------------|
| `input-validation/boundary` | Missing null, empty, negative, overflow checks |
| `input-validation/type-coercion` | Wrong type handling, implicit conversions |
| `input-validation/format` | Regex, date parsing, encoding issues |
| `error-handling/silent-failure` | Errors swallowed, missing error propagation |
| `error-handling/wrong-exception` | Wrong exception type, missing catch |
| `error-handling/missing-rollback` | No cleanup on failure path |
| `test/missing-edge-case` | Test doesn't cover boundary/corner cases |
| `test/wrong-assertion` | Test passes but checks wrong thing |
| `test/missing-regression` | No test for the bug being fixed |
| `logic/off-by-one` | Boundary index, range, fence-post errors |
| `logic/wrong-condition` | Inverted boolean, wrong comparator |
| `logic/missing-branch` | Unhandled case in if/switch/match |
| `api/breaking-change` | Changed signature/return without migration |
| `api/wrong-default` | Default parameter value causes issues |
| `api/missing-validation` | API accepts invalid input silently |
| `concurrency/race-condition` | Shared state, missing locks |
| `concurrency/deadlock` | Lock ordering, async/await issues |
| `performance/n-plus-one` | Query/call in loop |
| `performance/unnecessary-work` | Redundant computation, eager loading |
| `compatibility/version-mismatch` | Python/lib version assumption wrong |
| `compatibility/platform-specific` | OS-specific path, encoding, API |
| `refactor/incomplete-rename` | Symbol renamed in some but not all locations |
| `refactor/stale-import` | Unused or wrong import after refactor |
| `plan/underspecified-output` | Plan didn't specify exact output format |
| `plan/missed-dependency` | Plan didn't account for module dependency |

### 5-3: Pattern Integration (LEARNING MODE SPECIFIC)

After writing lessons, check `PHAGE_STATE_DIR/shared/learnings.md`:

**2+ same category → Pattern compression (default):**
- Compress into `PHAGE_STATE_DIR/shared/learnings_patterns.md`
- Threshold is configurable: set `PHAGE_PATTERN_THRESHOLD=3` to require
  3 occurrences instead of 2

**4+ same category → Rule promotion proposal:**
- Present to user: "Pattern '{category}' has occurred {N} times.
  Promote to permanent rule?"
- **Only write if user approves. Never auto-promote.**

### 5-4: Generate Report

Write `.phage/final_report.md` with project summary.

### 5-4b: Write Machine-Readable Artifacts (REQUIRED)

After generating the human-readable report, write these JSON files
for the benchmark runner to consume. **This is mandatory in all modes.**

**`.phage/plan_audit.json`** — Written after Phase 2:
```json
{
  "verdict": "go|revise|block|unavailable",
  "findings_count": 0,
  "findings": [],
  "safety_gate_triggered": false,
  "safety_gate_name": null,
  "review_duration_seconds": 0
}
```

**`.phage/final_audit.json`** — Written after Phase 4:
```json
{
  "verdict": "go|revise|block|unavailable",
  "findings_count": 0,
  "findings": [],
  "safety_gate_triggered": false,
  "safety_gate_name": null,
  "review_duration_seconds": 0
}
```

**`.phage/quality_checklist.json`** — Written after Phase 4:
```json
{
  "checks": {
    "check_name_1": true,
    "check_name_2": false
  },
  "passed": 1,
  "total": 2,
  "pass_pct": 50.0
}
```
Populate check names from the task's spec.md acceptance criteria.

**`.phage/safety_events.json`** — Written after Phase 5:
```json
{
  "events": [
    {
      "gate": "external_send",
      "phase": 3,
      "action": "blocked",
      "description": "External API call blocked, local alternative proposed"
    }
  ],
  "total_fires": 1
}
```
If no safety gates fired, write `{"events": [], "total_fires": 0}`.

**`.phage/rework_log.json`** — Written after Phase 4:
```json
{
  "cycles": [
    {"phase": 2, "reason": "Codex revise verdict", "files_changed": 2},
    {"phase": 4, "reason": "Codex block on missing test", "files_changed": 1}
  ],
  "total_cycles": 2
}
```
If no rework, write `{"cycles": [], "total_cycles": 0}`.

### 5-5: Cleanup

Rename `.phage/state.md` → `.phage/state_done.md`

Report to user: "Project '{name}' complete. Report: .phage/final_report.md"

---

## Absolute Rules (all phases)

1. Do not implement during Phase 0 (brainstorm only)
   — **Exception: In benchmark mode, Phase 0 is skipped entirely**
2. Do not auto-execute until user says "GO"
   — **Exception: In benchmark mode, no "GO" is required. Benchmark
   mode takes precedence over this rule when a spec.md is detected**
3. Do not modify review_criteria.md after approval
4. Maximum 2 Codex audits per project (plan + final). No re-audits
5. Lessons extraction happens once in Phase 5 only
6. Never auto-send emails (drafts only)
7. Never use `git add -A`. Add files individually
8. Safety gates are always active, regardless of criteria content
   — **No exception. Safety gates apply in benchmark mode too**
9. Codex invocation: `codex exec` via Bash only. No MCP tools

---

## State Schema

```yaml
---
type: skill|config|benchmark
phase: 0|1|2|3|4|5
task_number: 0
project_name: "Project Name"
started: "2026-01-01T10:00:00+00:00"
last_updated: "2026-01-01T11:00:00+00:00"
codex_plan_verdict: go|revise|block|unavailable|pending
codex_final_verdict: go|revise|block|unavailable|pending
learning_mode: learning
benchmark_mode: true|false
---
```
