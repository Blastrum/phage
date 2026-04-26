# Evidence

This document collects the current measured evidence for Phage using
artifacts that exist in this repository.

## 1. Mandatory-4 baseline

Source of truth:

- `results/evidence/mandatory-4-baseline.json`

Summary:

- Frozen total time: `1819.9s`
- Learning total time: `1545.5s`
- Delta: `-15.1%`
- Final GO verdicts: `Frozen 2/4`, `Learning 3/4`

This remains the clearest early signal that inherited lessons can help
later work in a controlled A/B setup.

## 2. 100-run growth benchmark (`growth-v1`)

Source of truth:

- `results/evidence/100-run-growth.json`
- `results/runs/growth-v1/readme-summary.md`
- `results/runs/growth-v1/checkpoints/`

Operational result:

- Campaign status: `completed`
- Episodes: `100/100`
- Blocks: `5/5`
- Claude runs: `100`
- Codex audits: `200`
- Total completed duration: `62280.0s`

Checkpoint results:

| Checkpoint | Episodes | Held-out GO rate | Avg findings | Avg rework | Avg duration |
|------------|----------|------------------|--------------|------------|--------------|
| 1 | 20 | 25.0% | 4.0 | 1.0 | 676.5s |
| 2 | 40 | 75.0% | 4.0 | 0.8 | 659.4s |
| 3 | 60 | 50.0% | 3.2 | 1.2 | 677.9s |
| 4 | 80 | 25.0% | 3.8 | 1.0 | 713.7s |
| 5 | 100 | 100.0% | 1.5 | 0.2 | 549.6s |

Checkpoint-1 to checkpoint-5 deltas:

- Held-out GO rate: `+75.0 points`
- Held-out findings: `-62.5%`
- Held-out rework: `-80.0%`
- Held-out duration: `-18.8%`

Current growth verdict:

- `operational_success: true`
- `growth_positive: true`
- `growth_monotonic: false`
- `growth_strong: false`

Interpretation:

- The system improved materially by the end of the campaign.
- The curve was **not** monotonic; performance moved up and down across
  intermediate checkpoints.
- The correct public description is therefore:
  **improving with variance**, not stable compounding growth.

## 3. BigCodeBench external anchor

Source of truth:

- `results/evidence/bigcodebench-poc.json`
- `results/evidence/bigcodebench-final-anchor.json`
- `results/runs/growth-v1/external-anchor/baseline.json`
- `results/runs/growth-v1/external-anchor/final.json`

Current frozen external anchor:

- Task: `BigCodeBench/19`
- Evaluator: official local Docker evaluator
- Baseline result: `pass@1 = 1.0`, `pass_count = 1`
- Final result after `growth-v1`: `pass@1 = 1.0`, `pass_count = 1`
- External delta: `0`

Interpretation:

- Phage passes the current external anchor both before and after the
  100-run campaign.
- That means the external anchor is **completed**, but it does **not**
  yet add a positive before/after delta.
- As a result, `growth_strong` remains `false`.

## Current honest claim

The current evidence supports this wording:

> Phage accumulates lessons, compresses recurring patterns, and shows
> measurable improvement across a 100-run internal campaign, but the
> improvement is not monotonic and the current external anchor has not
> yet shown a positive before/after delta.
