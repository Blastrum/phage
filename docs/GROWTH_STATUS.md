# Growth Benchmark Status

Last updated: 2026-04-02 23:20 JST

## Current state

The first full growth campaign, `growth-v1`, has **completed**.

- campaign scope: `100` episodes
- training episodes: `80`
- held-out episodes: `20`
- blocks: `5/5`
- status: `completed`
- latest checkpoint: `checkpoint-05`

The separate BigCodeBench external anchor is also **completed**.

## Final result snapshot

Canonical evidence:

- `results/evidence/100-run-growth.json`
- `results/evidence/bigcodebench-final-anchor.json`
- `results/runs/growth-v1/readme-summary.md`

Growth result:

- `operational_success: true`
- `growth_positive: true`
- `growth_monotonic: false`
- `growth_strong: false`

Checkpoint 1 -> 5 deltas:

- held-out GO rate: `+75.0 points`
- held-out findings: `-62.5%`
- held-out rework: `-80.0%`
- held-out duration: `-18.8%`

Learning-state totals at checkpoint 5:

- episode lessons: `267`
- compressed patterns: `9`
- lesson reuse events: `99`

## External anchor result

Current external anchor:

- benchmark: `BigCodeBench/19`
- baseline: `1/1 pass`
- final: `1/1 pass`
- external delta: `0`

This means the external anchor is complete, but it does not yet raise the
campaign to `growth_strong`.

## Interpretation

The current honest summary is:

> Phage improved materially across the 100-run campaign, but the
> improvement was not monotonic, and the current external anchor did not
> produce a positive before/after delta.

In other words:

- the system shows **real growth**
- the curve still shows **variance**
- the strongest public claim is **not** yet stable compounding growth

## What has been verified

- full 100-run campaign completed end to end
- all 5 checkpoints were written
- aggregate evidence and README summary were regenerated
- learned-state accumulation, compression, and reuse all occurred
- external anchor baseline/final artifacts were written back into the
  growth run

## What remains open

- broaden the external anchor from the current one-task pack to a larger
  frozen pack
- decide whether to promote current messaging beyond
  "improving with variance"

## Operator note

Claude benchmark runs on this machine must use the claude.ai subscription
path, not `ANTHROPIC_API_KEY`, or the benchmark may fail on API-credit
routing before the run itself is actually blocked.
