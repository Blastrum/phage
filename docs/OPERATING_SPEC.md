# Phage Operating Specification vNext

## Purpose

Phage is a completion engine for Claude Code.

Its public job is simple:

- understand the goal enough to act safely
- drive the task toward a finished result
- stop clearly at dangerous or ambiguous boundaries
- return a concise finish report

This document defines the public completion-first behavior.

Older benchmark and cross-model audit assets remain in the repository as
research/internal material. They are no longer the public operating model.

## Product Principles

1. Completion over discussion
2. Minimal clarification, only when risk demands it
3. Safe stopping boundaries over false confidence
4. One bounded self-check, not a recursive audit loop
5. Finish artifacts should tell the human exactly what happened

## Public Pipeline

Phage exposes four stages.

### Scope Lock

- read the request
- inspect repo context
- ask only the minimum question required for safe execution
- record assumptions and stop boundaries

### Plan

- define intended changes
- define likely impact area
- define verification approach
- define what "done" means for the current task

### Execute

- perform the work
- keep a bounded execution log
- recover from ordinary failures
- stop on explicit safety boundaries

### Finish

- run one bounded self-check
- summarize changes
- summarize verification
- summarize remaining risk and next human step

## Public Modes

### Default

Completion-first behavior. Keep moving unless a real boundary is hit.

### Watcher

More conservative behavior. Escalate earlier.

Watcher adds additional stop conditions for:

- broad file changes
- migration or DB changes
- branch operations
- external connection setting changes
- repeated failure patterns

## Public Artifacts

Phage centers its public state on:

- `.phage/plan.md`
- `.phage/execution_log.md`
- `.phage/finish_report.md`
- `.phage/safety_events.json`

Optional helper file:

- `.phage/state.md`

## Stop Conditions

Phage must stop and return control to the human when it hits:

- secrets
- destructive operations
- external sends
- irreversible external side effects
- missing credentials
- materially ambiguous scope

Watcher mode adds its own stricter boundaries.

## Completion Definition

For the public product, a task is complete when:

- the requested repo changes are reflected in the relevant artifacts
- verification ran where possible, or the inability to verify is explained
- dangerous actions were not taken without approval
- the finish report states what changed and what the human should do next

## Public Non-Goals

Phage v1 is not:

- a browser-first app builder
- a hosted autonomous runner
- a large-scale orchestration control plane
- a cross-model audit product

## Research Track

The repository still contains a research track for benchmark and historical
comparison:

- internal benchmark adapters
- benchmark harness scripts
- Codex-based reviewer assets
- legacy learning documentation

Those assets should not redefine the public product contract.
