# Contributing to Phage

## Running the benchmark

### Prerequisites

- Python 3.10+
- [Claude Code](https://claude.ai/code) (for the worker adapter)
- [Codex CLI](https://github.com/openai/codex) (for the reviewer)

### Quick start: single-task preflight

> **Note:** Runner scripts are in active development. The commands below
> will be available once `benchmark/run.py` and `examples/quick-start/run-one-task.py`
> are implemented. For now, see `results/latest/` for sample output from
> completed benchmark runs.

```bash
# Coming soon:
cd examples/quick-start
python run-one-task.py
```

### Full benchmark

```bash
# Coming soon:
cd benchmark
python preflight.py    # Validate setup (4 Codex calls)
python run.py           # Full Twin Run (up to 24 Codex calls)
```

Results appear in `results/runs/<timestamp>/`.
To update the public snapshot: copy selected outputs to `results/latest/`.

## Adding an adapter

An adapter connects Phage to a worker AI (the agent that builds code).

### Minimal contract

An adapter directory must contain:

```
adapters/<name>/
  README.md            # Setup instructions
  phage.md             # Public user-facing adapter (learning enabled)
```

The public adapter (`phage.md`) must:
- Read from `PHAGE_STATE_DIR/shared/learnings.md` before planning
- Write new lessons to the same path after execution
- Support pattern compression at 3 same-category occurrences

#### Benchmark-only frozen variant (optional)

For benchmark comparison, adapters may also include a frozen variant
(`phage-frozen.md`) that disables all learning reads and writes.
This is an internal testing adapter and is not installed as a public command.

### Current adapters

- `claude-code` — Claude Code (Anthropic)

## Adding a reviewer

A reviewer connects Phage to an auditor AI (the model that reviews
the worker's output).

### Minimal contract

A reviewer directory must contain:

```
reviewers/<name>/
  README.md            # Setup instructions
  review-prompt.md     # The prompt template sent to the reviewer
```

The review prompt must accept:
- A plan or completed output to review
- A rubric (quality checklist for the task)

The reviewer must return:
- `verdict`: `go` or `block`
- `findings`: list of issues found
- `confidence`: assessment confidence level

### Current reviewers

- `codex` — Codex CLI (OpenAI)

## Code style

- Python: standard library only (no external dependencies in v1)
- Documentation: English
- Commits: conventional commits preferred

## Questions?

Open an issue or start a discussion.
