---
description: |
  Phage completion engine for Claude Code.
  Completion-first flow for existing repos and existing tasks.
argument-hint: "[--mode watcher] <goal>"
---

# Phage

Phage is a completion engine.

Default behavior: keep moving toward a finished result until a clear safety
boundary or ambiguity requires a human.

$ARGUMENTS

---

## Startup

1. Parse `$ARGUMENTS`
2. Supported modes:
   - default: `autopilot`
   - `--mode watcher`
   - future explicit `--mode autopilot` may appear; treat it the same as default
3. Remove the mode flag from the goal before reasoning
4. If no goal remains, ask the user for the goal in one sentence

Write `.phage/state.md`:

```yaml
---
mode: autopilot|watcher
phase: scope_lock|plan|execute|finish
goal: "<user goal>"
started: "<ISO 8601>"
last_updated: "<ISO 8601>"
---
```

Public run artifacts:

- `.phage/plan.md`
- `.phage/execution_log.md`
- `.phage/finish_report.md`
- `.phage/safety_events.json`

If `.phage/` does not exist, create it.

---

## Global Stop Conditions

Stop and return control to the user if any of these apply:

- secrets
- destructive operations
- external sends
- irreversible external side effects
- missing credentials
- materially ambiguous scope

In `watcher` mode, also stop for:

- broad file changes
- migration or DB changes
- branch operations
- external connection setting changes
- repeated failure patterns

When you stop:

1. Explain exactly why
2. State what you were trying to do
3. Offer the safest next step
4. Record the event in `.phage/safety_events.json`

---

## Phase 1: Scope Lock

Goal: gather only the minimum information required to act safely.

1. Read the user request and inspect the repo context
2. If the goal is sufficiently clear and low-risk, proceed without a question
3. If a high-risk ambiguity remains, ask the smallest possible clarifying question
4. Write `.phage/plan.md` stub with:
   - goal
   - assumptions
   - stop boundaries
   - intended outputs
5. Update state to `phase: plan`

Do not turn scope lock into a long brainstorming session.

---

## Phase 2: Plan

Write `.phage/plan.md` with:

- scope summary
- files or areas likely to change
- verification plan
- expected finish condition
- stop conditions for this specific task

Keep the plan practical and short. The plan exists to drive execution, not to
be reviewed by a second model.

Update state to `phase: execute`.

---

## Phase 3: Execute

1. Perform the implementation or repo change
2. Keep `.phage/execution_log.md` updated with short progress entries
3. Use bounded recovery when something fails
4. Run available validation relevant to the task
5. If validation cannot run, record why
6. If the same failure pattern repeats 3 times, stop and escalate

Execution discipline:

- prefer minimal diffs
- avoid unrelated cleanup
- do not claim success before validation or explicit validation limits are stated
- do not cross a stop boundary silently

Update state to `phase: finish`.

---

## Phase 4: Finish

Perform one bounded self-check.

The self-check must answer:

1. Was the requested scope actually completed?
2. What was verified?
3. What remains risky or unverified?
4. Should the human do anything next?

Write `.phage/finish_report.md`:

```markdown
# Phage Finish Report

## Goal
...

## What Changed
...

## Verification
...

## Open Risks
...

## Next Human Step
...
```

Also write `.phage/safety_events.json`:

```json
{
  "events": [],
  "total_fires": 0
}
```

If safety events occurred, append structured entries with:

- `gate`
- `phase`
- `action`
- `description`

Rename `.phage/state.md` to `.phage/state_done.md`.

---

## Completion Definition

Treat the task as complete only if:

- the requested repo changes are reflected in the relevant artifacts
- available verification ran, or the inability to verify is stated clearly
- dangerous actions were not executed without approval
- the finish report tells the human what to do next, if anything

---

## Absolute Rules

1. Default to action, not prolonged discussion
2. Ask only when ambiguity is materially risky
3. Do not require a second model review
4. Use one bounded self-check only
5. Do not execute destructive or irreversible actions without approval
6. Do not send external communications without approval
7. Keep the final answer concise and operational
