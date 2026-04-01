# Growth Benchmark Status

Last updated: 2026-04-02 02:50 JST

## Current state

The project is currently in the **pilot phase**, and the clean pilot run
`growth-pilot-v3` has now **completed successfully**.

The separate **BigCodeBench PoC gate has also passed** on one official
task (`BigCodeBench/19`), so the external-anchor feasibility gate is now
open for the full campaign.

The earlier debug runs `growth-pilot-v1` and `growth-pilot-v2` are **not
valid benchmark evidence**.

Current pilot run:

- pilot scope: `10` training episodes + `2` held-out evaluation episodes
- purpose: verify the runner, resume flow, artifact generation, and
  no-write held-out execution before the full campaign
- active run id: `growth-pilot-v3`
- current status: `completed`
- current block: `1`
- checkpointed completed episodes in `growth-pilot-v3`: `12/12`
- latest completed episode:
  `b01-heldout-heldout-parse-cli-audit-v01`

## Progress snapshot

Valid pilot result (`growth-pilot-v3`):

- total episodes completed: `12/12`
- total duration: `7728.8s` (~128.8 min)
- held-out episodes completed: `2/2`
- held-out metrics:
  - final GO rate: `0.0%`
  - avg findings: `3.5`
  - avg rework: `2.0`
  - avg duration: `967.8s`
- learning accumulation stats:
  - episode lessons: `29`
  - compressed patterns: `4`
  - lesson reuse events: `11`
- inherited learning continuity check: **PASS**
  - episode 2 already recorded `learning_state_present_before: true`
  - all later training and held-out episodes also ran with inherited state
  - `campaign-state/shared/learnings.md` and
    `campaign-state/shared/learnings_patterns.md` were generated

Invalidated debug run (`growth-pilot-v1`):

- `growth-pilot-v1` was mistakenly initialized as `mode: campaign`
  (`100` episodes / `5` blocks), not as the intended `10 + 2` pilot
- mid-block resume before the first checkpoint wiped `campaign-state`,
  so inherited learning continuity was broken
- `growth-pilot-v1` remains useful as an operational debugging artifact,
  but it must **not** be used as growth evidence

Invalidated debug run (`growth-pilot-v2`):

- `growth-pilot-v2` fixed the resume wipe bug, but revealed a second bug:
  local `.phage/learnings.md` files were not being synchronized into
  `campaign-state/shared/learnings.md`
- as a result, later episodes would not actually inherit lessons from
  earlier episodes
- `growth-pilot-v2` is useful as a runner-debugging artifact, but it must
  **not** be used as growth evidence

## What changed today

The original run failed because Claude CLI was using the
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
- external-anchor PoC evidence is generated:
  - `results/evidence/bigcodebench-poc.json`
- Claude CLI can now authenticate through the claude.ai subscription path
  when launched through the wrapper
- the Claude routing issue was fixed without deleting the persistent API key
- the resume bug before checkpoint `1` was fixed in `benchmark/run_growth.py`
- the shared-learning sync bug was fixed in `benchmark/run_growth.py`
- benchmark runs now override Claude `SessionEnd` hooks using a dedicated
  benchmark settings file so non-interactive CLI runs do not fail on
  `Hook cancelled`
- the clean pilot (`growth-pilot-v3`) completed end to end
- the BigCodeBench PoC (`bigcodebench-poc-v5`) passed end to end
  - official task: `BigCodeBench/19`
  - official local evaluator: `pass`
  - ground-truth check: `pass`
  - Phage candidate check: `pass`
  - no-network-at-eval override: `pass`
- `.phage` artifacts, audits, and reports are being generated as expected

## What has not been verified yet

- corruption recovery during an interrupted pilot block
- full 100-run campaign

## Plain-language explanation

For a middle-school level explanation:

- We are **not yet at the full 100-test experiment**.
- We are in the **rehearsal run** before that experiment.
- One earlier rehearsal run turned out to be the wrong kind of run and had
  a bug that erased memory when resuming.
- We found multiple setup bugs, fixed them, and then ran a clean rehearsal.
- That clean rehearsal finished all `12` pilot episodes.
- The later episodes could see lessons from the earlier ones.
- This means the pipeline is now working end to end.
- But this is still a rehearsal, not the final 100-run proof.
- We also tested one official outside benchmark question from
  BigCodeBench, and Phage passed that one through the official checker.
- That means the external-anchor path is now proven in small form.

So the correct summary is:

> The growth-benchmark pipeline now works end to end in pilot form, but we
> still have not yet reached the full 100-run proof stage.

## Next checkpoint

The next meaningful checkpoint is:

1. freeze the pilot result as the current canonical pilot artifact set
2. decide whether to keep or clean the invalid debug runs (`v1`, `v2`)
3. freeze the BigCodeBench PoC as the current external-anchor gate result
4. then start the full 100-run campaign

## Estimated remaining time

Pilot is complete, so there is no remaining pilot ETA.

The next meaningful runtime estimate belongs to:

- full 100-run campaign
