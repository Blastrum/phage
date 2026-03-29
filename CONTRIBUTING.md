# Contributing to TwoPass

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

An adapter connects TwoPass to a worker AI (the agent that builds code).

### Minimal contract

An adapter directory must contain:

```
adapters/<name>/
  README.md            # Setup instructions
  twopass-frozen.md    # Skill/prompt with learning disabled
  twopass-learning.md  # Skill/prompt with learning enabled
```

The frozen variant must:
- Skip all learning reads (return empty state)
- Skip all learning writes (discard lessons)
- Otherwise behave identically to the learning variant

The learning variant must:
- Read from `TWOPASS_STATE_DIR/shared/learnings.md`
- Write to the same path
- Support pattern compression at 3 same-category occurrences

### Current adapters

- `claude-code` — Claude Code (Anthropic)

## Adding a reviewer

A reviewer connects TwoPass to an auditor AI (the model that reviews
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
