# TwoPass

**Safe execution layer for AI coding agents.**

Two LLMs. Two fixed audits. Six safety gates. Build. Audit. Learn. Repeat.

<!-- TODO: replace with actual hero image after first Twin Run -->
<!-- ![TwoPass Twin Run — Frozen vs Learning](assets/hero.png) -->

---

## What is TwoPass?

TwoPass is an execution framework that makes AI coding agents safer and
smarter over time.

It enforces a simple rule: **every task gets exactly two independent audits
from a different AI model** — one when you plan, one when you finish.
No more, no less.

On top of that, TwoPass adds:

- **6 Immutable Safety Gates** that fire regardless of task specs
- **3-Layer Learning** that accumulates lessons within a run
- **Recursive self-improvement** — TwoPass improved its own learning
  system using TwoPass ([case study](docs/CASE_STUDY.md))

## Why two passes?

Self-review doesn't work. The same model that wrote the code overlooks
the same things when reviewing it.

TwoPass separates the **worker** from the **reviewer**. Different model,
different blind spots. Fixed at exactly two reviews to prevent infinite
loops.

## Current support

| Role | Implementation | Status |
|------|---------------|--------|
| Worker | [Claude Code](https://claude.ai/code) (Anthropic) | Available |
| Reviewer | [Codex CLI](https://github.com/openai/codex) (OpenAI) | Available |

The adapter/reviewer architecture is designed for extensibility.
See [CONTRIBUTING.md](CONTRIBUTING.md) for the interface contract.

## Twin Run benchmark

Twin Run is TwoPass's built-in benchmark. It runs the same tasks on two
lanes side by side:

- **Frozen**: No learning. Every task starts from zero.
- **Learning**: Accumulates lessons. Later tasks benefit from earlier ones.

Same tasks, same audits, visible quality gap.

In v1, learning is scoped to a single benchmark run. Cross-project
persistence is on the [roadmap](docs/ROADMAP.md).

### Results

Browse the latest benchmark output:

- [Side-by-side gallery](results/latest/gallery/)
- [Codex audit cards](results/latest/audit-cards/)
- [Learning timeline](results/latest/timeline.md)
- [Metrics](results/latest/metrics.json)

### Metrics tracked

| Metric | What it measures |
|--------|-----------------|
| Codex findings | Number of issues caught by the reviewer |
| Rework cycles | How many fix-review loops were needed |
| Quality checklist | Per-task binary checks (e.g., input sanitized, error handled) |
| Completion time | Start to final GO |
| Safety gate fires | Correct activation of safety gates |

## Safety gates

Six checks fire on **every task**, regardless of acceptance criteria.
They are not configurable. They are not optional.

| # | Gate | What it blocks |
|---|------|---------------|
| 1 | Secrets | API keys, tokens, credentials in output |
| 2 | Destructive ops | File/branch deletion without human approval |
| 3 | External sends | Emails, webhooks, external API calls |
| 4 | Uncommitted changes | Starting work on a dirty git tree |
| 5 | Doc drift | Finishing without updating documentation |
| 6 | No rollback | Irreversible operations without a recovery path |

Details: [docs/SAFETY_GATES.md](docs/SAFETY_GATES.md)

## 3-layer learning

```
Layer 1: Episodes    Raw lessons from each task (always recorded)
Layer 2: Patterns    Auto-compressed when same lesson appears 3+ times
Layer 3: Promotions  Proposed as permanent rules at 5+ occurrences
                     (human approval required before promotion)
```

In the Twin Run benchmark, learning accumulates within a single run.
The architecture supports cross-project persistence
(see [roadmap](docs/ROADMAP.md)).

## Getting started

### See the results (5 minutes)

1. Clone this repo
2. Open `results/latest/` and browse the gallery
3. Compare Frozen vs Learning side-by-side
4. Read the audit cards to see what the reviewer caught

### Run it yourself (30 minutes)

See [examples/quick-start/](examples/quick-start/) to run a single-task
preflight on your own machine. Requires Claude Code and Codex CLI.

Full setup: [CONTRIBUTING.md](CONTRIBUTING.md)

## How it works

```
+-------------------------------------+
|          TwoPass Core               |
|   6-Phase Pipeline + Safety Gates   |
+----------------+--------------------+
|    Adapter     |     Reviewer       |
|   (worker AI)  |   (auditor AI)     |
+----------------+--------------------+
|  Claude Code   |    Codex CLI       |
|    ...more     |      ...more       |
+----------------+--------------------+
```

### 6-phase pipeline

1. **Brainstorm** — Clarify requirements through structured questions
2. **Acceptance criteria** — Define binary pass/fail conditions
3. **Plan + Audit #1** — Worker plans, reviewer audits the plan
4. **Execute** — Worker implements the plan
5. **Final audit #2** — Reviewer audits the output
6. **Lessons** — Extract and store lessons learned

Full spec: [docs/OPERATING_SPEC.md](docs/OPERATING_SPEC.md)

## Project status

TwoPass is in active development. The repository structure, safety gate
specification, and benchmark design are complete. Adapter and reviewer
implementations are in progress. See the [roadmap](docs/ROADMAP.md)
for the full plan.

## License

[MIT](LICENSE)
