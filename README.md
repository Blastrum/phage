# Phage

**Completion engine for Claude Code.**

Tell it what you want done. Phage scopes the job, makes a plan, executes,
checks the result once, and returns a finished handoff instead of a half-done
conversation.

Phage is no longer positioned as a cross-model audit product. The public
surface is now completion-first: hands-free execution up to a safe stopping
boundary.

---

## Hero

**やりたいことを言えば、成果物まで自走する。**

**危険な境界では止まり、戻せる範囲は自動で進める。**

---

## What Phage Is

Phage is a completion engine for existing repositories and existing tasks.

It is designed for developers who already use Claude Code and want a command
that keeps moving until the work is in a PR-ready or handoff-ready state.

Phage does not promise "one-shot app generation." It aims to finish real work
inside a real repo:

- clarify the request enough to act
- create an execution plan
- implement or fix the changes
- run available checks
- summarize what changed, what was verified, and what is still left

---

## Public Interface

```text
/phage "<goal>"
/phage --mode watcher "<goal>"
```

Default mode is completion-first. `watcher` is the more conservative profile.

Examples:

```text
/phage "Finish the failing auth callback fix and update the docs."
/phage --mode watcher "Refactor the cache invalidation flow and run relevant tests."
```

---

## Execution Model

Public behavior is intentionally reduced to four stages.

### 1. Scope Lock

Phage reads the request, checks the repo state, and asks only the minimum
questions needed to avoid a materially risky mistake.

### 2. Plan

Phage writes a concrete plan with:

- intended changes
- likely impact area
- verification approach
- stop conditions

### 3. Execute

Phage performs the work, recovers from ordinary failures, and keeps a bounded
execution log.

### 4. Finish

Phage performs one bounded self-check, then returns:

- what changed
- what was verified
- what was blocked or skipped
- what the human should do next, if anything

---

## Modes

### Default

Moves toward completion as far as it safely can.

### Watcher

Stops earlier and escalates more often. Use this when you want a tighter human
checkpoint policy.

Watcher adds extra stop conditions for:

- broad file changes
- migration or DB changes
- branch operations
- external connection changes
- repeated failure patterns

---

## Safety Boundaries

Phage stops instead of guessing when it hits any of these boundaries:

- secrets
- destructive operations
- external sends
- irreversible external side effects
- missing credentials
- materially ambiguous scope

The public product promise is not "never stop." The promise is "keep moving
until the safe boundary, then stop clearly."

---

## What "Complete" Means

In v1, a task is considered complete when:

- the requested repo changes are reflected in code, config, docs, or scripts
- available verification ran, or the reason it could not run is stated
- dangerous or irreversible actions were not executed without approval
- the human can see the next required action in one report

This is a completion engine for existing work, not a browser-first app builder
and not a hosted autonomous runner.

---

## Quick Start

### Prerequisites

- [Claude Code](https://claude.ai/code)
- an existing repository or working directory

No Codex CLI requirement for the public `/phage` flow.

### Install the public command

Copy [adapters/claude-code/phage.md](adapters/claude-code/phage.md) into your
Claude Code commands directory, then invoke `/phage` inside Claude Code.

### Public artifacts

During a run, Phage centers its state on these files:

- `.phage/plan.md`
- `.phage/execution_log.md`
- `.phage/finish_report.md`
- `.phage/safety_events.json`

These artifacts are optimized for completion, not benchmark research.

---

## Research Appendix

Phage still keeps its earlier benchmark and cross-model audit work in this
repository, but that material is now research/internal context rather than the
front-door product story.

Research entry points:

- [benchmark/README.md](benchmark/README.md)
- [docs/BENCHMARK_EXTERNAL.md](docs/BENCHMARK_EXTERNAL.md)
- [docs/CROSS_PROJECT_LEARNING_REPORT.md](docs/CROSS_PROJECT_LEARNING_REPORT.md)
- [reviewers/codex/README.md](reviewers/codex/README.md)

Those assets describe legacy benchmark flows that use internal benchmark
commands and a Codex-based reviewer. They are not required for the public
completion engine.

---

## Repo Layout

- `adapters/claude-code/` — public Claude Code command plus internal benchmark adapters
- `docs/` — operating spec, roadmap, release notes, and research docs
- `benchmark/` — internal research harness and task packs
- `reviewers/` — internal research reviewer assets

---

## Current Scope

Phage v1 is for:

- existing repos
- existing tasks
- implementation + validation + handoff

Phage v1 is not for:

- browser-first app generation
- cloud-hosted autonomous execution
- large-scale multi-agent orchestration
- cross-model review as the main product promise

---

## Status

Phage is being repositioned from a benchmark-led cross-model audit engine to a
completion-first execution product. Some older docs remain in the repository as
research context. When in doubt, follow:

- this README
- [docs/OPERATING_SPEC.md](docs/OPERATING_SPEC.md)
- [adapters/claude-code/phage.md](adapters/claude-code/phage.md)
