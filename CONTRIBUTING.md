# Contributing to Phage

## Product Direction

Phage is now a **completion engine** for Claude Code.

The public product is centered on:

- hands-free execution toward a finished result
- clear stop boundaries
- concise finish artifacts

Cross-model audit and benchmark assets still live in this repository, but they
are now research/internal tracks rather than the main product story.

## Public Development

### Prerequisites

- Python 3.10+ for benchmark and utility scripts
- [Claude Code](https://claude.ai/code) for the public worker adapter

The public `/phage` flow does **not** require Codex CLI.

### Public adapter

The public adapter lives in:

```text
adapters/claude-code/phage.md
```

It should implement the completion-first behavior described in
[docs/OPERATING_SPEC.md](docs/OPERATING_SPEC.md).

Public run artifacts should center on:

- `.phage/plan.md`
- `.phage/execution_log.md`
- `.phage/finish_report.md`
- `.phage/safety_events.json`

## Internal Research Track

Benchmark and reviewer assets are retained for research and historical
comparison.

Research-specific entry points:

```text
adapters/claude-code/phage-learning.md
adapters/claude-code/phage-frozen.md
benchmark/
reviewers/codex/
```

These assets may depend on Codex CLI and legacy benchmark assumptions. Do not
reintroduce them as public prerequisites.

## Adding an Adapter

An adapter connects Phage to a worker AI.

### Public adapter contract

An adapter directory must contain:

```text
adapters/<name>/
  README.md
  phage.md
```

The public adapter should:

- accept a natural-language goal
- support `watcher` mode
- drive the 4-stage completion flow
- emit completion artifacts instead of benchmark audit artifacts

### Research-only benchmark variants

Adapters may also include internal benchmark commands such as:

- `phage-learning.md`
- `phage-frozen.md`

These are not public commands.

## Adding a Reviewer

Reviewer implementations are now considered **research assets** unless the
product direction changes again.

If you add one, keep it isolated under:

```text
reviewers/<name>/
```

Do not make a reviewer a public prerequisite without updating the product spec
and README.

## Code Style

- Python: standard library only where practical
- Documentation: English
- Public docs should describe completion-first behavior

## Questions?

Open an issue or start a discussion.
