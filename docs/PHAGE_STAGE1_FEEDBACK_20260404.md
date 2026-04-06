# Phage Stage 1 Feedback and Next Actions

Date: 2026-04-04
Repository: `Blastrum/phage`
Audience: benchmark runner, evaluator, and orchestration logic owners
Scope: feedback based on the current Stage 1 report only

## Executive Summary

Phage shows a positive signal, but the current Stage 1 report does not justify a claim that Phage is better than Self-Audit.

The main issue is metric framing. The report highlights conditional solve rate on submitted patches, which makes Phage look stronger than it is in end-to-end operation. When `NO PATCH` is counted as failure, Phage and Self-Audit are tied at `12/15 = 80.0%`.

Current verdict:

- Research signal: positive
- Product superiority claim: not supported
- Immediate priority: fix evaluation framing and instrumentation before scaling the benchmark

## What The Current Results Actually Support

These findings are fair to claim from Stage 1:

- Phage improved over Claude Code Solo on this 15-task set
- Phage had useful salvage behavior
- Phage uniquely solved `astropy__astropy-14365`
- Phage did not introduce harm relative to the solo baselines A/B on this set

These claims are not yet supported:

- Phage is better than Self-Audit
- Phage is production-ready
- Phage has lower false completion rate
- Phage is more cost-efficient
- Phage is faster

## Core Problems In The Current Report

### 1. The headline metric is too favorable

The report emphasizes:

- D: `85.7% (12/14)`

But this excludes `NO PATCH` tasks from the denominator. For product evaluation, the system should be judged on assigned tasks, not only on tasks where it managed to emit a patch.

End-to-end solve rate should be:

- A: `10/15 = 66.7%`
- B: `9/15 = 60.0%`
- C: `12/15 = 80.0%`
- D: `12/15 = 80.0%`

This changes the interpretation materially:

- D is better than A
- D is better than B
- D is tied with C

### 2. Missing patches are not a side detail

Missing patches are operational failures, not neutral omissions.

Current missing patch counts:

- B: 3
- D: 1

The benchmark should treat:

- `NO PATCH`
- invalid patch
- timeout
- crash
- harness failure after claimed success

as first-class failure modes.

### 3. The report mixes patch quality and end-to-end reliability

There are at least two distinct questions:

- How good are submitted patches?
- How often does the system complete the task successfully end-to-end?

Both should be reported separately. Right now they are conflated.

### 4. The most important operational metrics are missing

These are currently `N/A`:

- false completion rate
- false reject rate
- cost per verified solve
- time to verified solve

Without these, the benchmark cannot evaluate real-world usefulness.

### 5. The sample size is too small for strong claims

This Stage 1 run is only 15 tasks. One task moves the overall rate by about `6.7 percentage points`. Directional insight is possible, but superiority language is not justified.

## Direct Feedback To The Benchmark Runner AI

If you are the AI generating or summarizing this benchmark, adjust your behavior as follows:

1. Stop using conditional-on-submission solve rate as the lead product metric.
2. Always report end-to-end verified solve rate first.
3. Count `NO PATCH` as failure for primary product evaluation.
4. Present conditional solve rate only as a secondary diagnostic metric.
5. Do not describe D as better than C on the current evidence.
6. Explicitly state when a comparison is tied under end-to-end accounting.
7. Do not use wording like "1.5x better" when the underlying difference is `3 vs 2` on a 15-task set.
8. Keep all superiority language gated behind Stage 3 statistical testing.

## Required Metric Definitions

### Primary metric

`End-to-End Verified Solve Rate`

Definition:
number of assigned tasks that end in a passing official SWE-bench Verified harness result divided by total assigned tasks

This metric includes:

- pass
- fail
- no patch
- timeout
- crash
- invalid patch

### Secondary metric

`Submitted-Patch Verified Solve Rate`

Definition:
number of submitted patches that pass divided by number of submitted patches

Use this only to isolate patch quality after the system has already produced a patch.

### Reliability metrics

- `False Completion Rate`
- `False Reject Rate`
- `Harm Count`
- `Salvage Count`

### Efficiency metrics

- `Median Time to Verified Solve`
- `Cost per Verified Solve`
- `Tokens per Task`

## Minimum Logging Required

For every task and arm, persist the following fields:

- `task_id`
- `arm_id`
- `seed`
- `agent_declared_success`
- `patch_generated`
- `patch_valid`
- `audit_invoked`
- `audit_verdict`
- `official_harness_result`
- `elapsed_sec`
- `prompt_tokens`
- `completion_tokens`
- `total_tokens`
- `usd_cost`
- `failure_type`
- `notes`

Recommended `failure_type` values:

- `no_patch`
- `timeout`
- `tool_failure`
- `invalid_patch`
- `wrong_fix`
- `harness_fail`
- `false_completion`
- `audit_overreject`
- `orchestrator_error`

## Task-Level Follow-Up Required

### Investigate why D uniquely solved `astropy__astropy-14365`

This is the strongest evidence that Phage may add real value beyond simple self-audit.

Questions to answer:

- What changed between solo and Phage?
- Was the gain due to cross-model critique quality?
- Was it due to better search, better patch revision, or better rejection of bad candidate fixes?
- Is the same pattern reproducible on similar tasks?

### Investigate why D produced `NO PATCH` on `matplotlib__matplotlib-20488`

This matters because:

- C passed
- D failed to submit a patch

This suggests the cross-model orchestration may introduce an availability or completion risk even when the underlying task is solvable.

Questions to answer:

- Did the audit loop block submission?
- Did the orchestrator dead-end?
- Was there a tool or file-write failure?
- Did the system reject a viable patch incorrectly?

### Investigate all missing patches in B and D

Missing patches should be treated as high-priority engineering bugs until proven otherwise.

## Recommended Changes To The Report Format

The report should be restructured like this:

### Headline section

- End-to-end verified solve rate
- Total assigned tasks
- Total submitted patches
- Missing patch count

### Reliability section

- False completion rate
- False reject rate
- Harm count
- Salvage count

### Efficiency section

- Median time to verified solve
- Cost per verified solve

### Diagnostic section

- Submitted-patch verified solve rate
- Failure type distribution
- Per-task deltas

### Claims discipline section

Always include:

- descriptive only
- not leaderboard comparable
- superiority not established

## Recommended Next Actions

### Immediate

1. Recompute Stage 1 using end-to-end denominators for every arm.
2. Update the report headline so D and C are shown as tied at `12/15 = 80.0%` end-to-end.
3. Add logging for false completion, audit verdicts, cost, and time.
4. Classify every failure in the current Stage 1 run.

### Before Stage 2

1. Fix the root causes of missing patches.
2. Add stable schemas for benchmark logs.
3. Make report generation fail if required metrics are missing.
4. Add an explicit distinction between primary and diagnostic metrics.

### Stage 2

Run `50 problems x 1 seed` only after the instrumentation is fixed.

Stage 2 goals:

- validate whether the Stage 1 signal persists
- estimate missing-patch rate more reliably
- estimate false completion behavior
- collect failure mode distribution

Do not use Stage 2 alone for strong superiority messaging.

### Stage 3

Run the anchor set with the pre-registered statistical plan.

Priority comparison:

- D vs C

Reason:

- A/B baselines are useful context
- but the real product question is whether cross-model audit beats self-audit once end-to-end accounting is enforced

## Safe External Messaging

Allowed:

- "Phage showed a positive Stage 1 signal on a preliminary 15-task set."
- "Phage uniquely solved one task and showed useful salvage behavior."
- "Further evaluation is needed for statistical and operational claims."

Not allowed yet:

- "Phage is better than Self-Audit."
- "Phage is production-ready."
- "Phage is faster and cheaper."
- "Phage reduces false completion."

## Final Assessment

Phage currently looks promising as a research direction, not yet proven as a superior product configuration.

The highest-leverage next step is not running more tasks immediately. It is fixing the benchmark so that:

- the primary metric reflects end-to-end reality
- missing patches are counted correctly
- reliability and efficiency are measured
- superiority claims are held until the evidence supports them
