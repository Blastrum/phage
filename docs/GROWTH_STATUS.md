# Growth Benchmark Status

Last updated: 2026-04-01 19:45 JST

## Current state

The 100-run growth benchmark has **not** started its full 100-episode
campaign yet.

The project is currently in the **pilot phase**:

- pilot scope: `10` training episodes + `2` held-out evaluation episodes
- purpose: verify the runner, resume flow, artifact generation, and
  no-write held-out execution before the full campaign
- current run id: `growth-pilot-v1`
- current status: `running`
- current block: `1`
- latest episode in progress:
  `b01-training-train-input-landing-html-v01`

## What changed today

The original pilot run failed because Claude CLI was using the
`ANTHROPIC_API_KEY` path instead of the claude.ai Max subscription path.
In this environment, the Web Max plan still had usage remaining, but the
CLI was hitting API-credit exhaustion.

To fix that, the operator path was changed so Claude benchmark runs now
start through a local wrapper that clears `ANTHROPIC_API_KEY` from the
current process only.

This does **not** delete the user's persistent API key. It only changes
the routing for the current Claude benchmark process.

Current example wrapper location on this machine:

- `C:\Users\PC_User\.codex\bin\invoke-claude-subscription.ps1`

## What has been verified

- growth runner implementation exists and validates successfully
- aggregate evidence outputs are generated:
  - `results/evidence/100-run-growth.json`
  - `results/runs/<run-id>/readme-summary.md`
- Claude CLI can now authenticate through the claude.ai subscription path
  when launched through the wrapper
- the pilot resumed past the previous `Credit balance is too low` failure
- `.phage` artifacts are now being generated for the first pilot episode

## What has not been verified yet

- pilot completion (`10 + 2`)
- checkpoint completion
- corruption recovery during an interrupted pilot block
- BigCodeBench PoC
- full 100-run campaign

## Plain-language explanation

For a middle-school level explanation:

- We are **not yet at the full 100-test experiment**.
- We are in the **rehearsal run** before that experiment.
- The rehearsal exists to make sure the machine works before we trust the
  big test.
- The main bug was not in Phage itself. It was that Claude CLI was trying
  to spend the wrong kind of credit.
- That routing bug has been fixed.
- The first rehearsal task is now actually running and producing files.

So the correct summary is:

> We have entered the growth-benchmark pipeline, but we are still in the
> pilot rehearsal stage, not the full 100-run proof stage yet.

## Next checkpoint

The next meaningful checkpoint is:

1. confirm the first pilot episode completes
2. confirm pilot block 1 continues without the old credit failure
3. confirm `episodes.jsonl` records a successful post-fix episode
4. continue toward full pilot completion
