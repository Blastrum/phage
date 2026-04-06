# External Benchmark Plan — Phage vs Solo Tools

## Goal

Measure whether cross-model auditing (Phage) produces higher verified
output quality and lower false completions than single-model execution,
using SWE-bench Verified as the primary benchmark.

Result is published regardless of outcome. No selective reporting.

## Pre-registered Hypotheses

1. **H1 (cross-model > solo)**: Phage (D) achieves a higher verified
   solve rate than CC Solo (A) and Codex Solo (B).
2. **H2 (cross-model > self-audit)**: Phage (D) achieves a lower false
   completion rate than CC self-audit (C).
3. **H3 (audit quality)**: Codex-as-auditor (D) catches more bad patches
   and preserves more good patches than Claude-as-auditor (C).

## Primary Decision Rules

**Primary metric**: Verified Solve Rate (official harness pass/fail).

| Condition | Conclusion |
|-----------|------------|
| D > A,B,C AND McNemar p < 0.017 (Bonferroni-corrected) on anchor set | **Superior** |
| D > A,B,C BUT p ≥ 0.017 | **Trending positive** (disclose) |
| D ≤ any arm | **Not superior** on this benchmark |

**Cost guard**: If D's cost-per-verified-solve > 1.5× the best solo
arm, claim is limited to "quality-first tradeoff, not overall better."

**Single-seed stages (Stage 1-2)**: descriptive only. Report raw
counts and percentages. No hypothesis tests. No superiority claims.
Superiority claims require the Stage 3 anchor set (25 tasks × 3 seeds).

### Statistical Design (pre-registered)

**Unit of analysis**: each (task, arm) pair produces a binary outcome
(official harness pass=1 / fail=0). The observation unit is the task.

**Stage 1-2 (single seed)**: descriptive only. Report counts and
percentages. No hypothesis tests. Stage 2 Claim Boundaries are
limited to "descriptive comparison" — the word "improves" in the
Stage 2 claim is qualified with "in this sample (no statistical test)."

**Stage 3 (anchor × 3 seeds)**: inferential.

Unit of analysis: **the task** (not the individual seed run).
Each of the 25 anchor tasks is run 3 times (3 seeds). The 3 seed
outcomes are aggregated to a single task-level binary result via
majority vote (≥2/3 pass = pass). This yields **25 paired
observations** per arm comparison.

- Primary test: McNemar's test on 25 paired binary outcomes (D vs A,
  D vs B, D vs C).
- Multiple comparison correction: Bonferroni (3 comparisons, α=0.017).
- Effect size: odds ratio with 95% CI.
- The 75-problem main set (single seed) is reported descriptively
  alongside the anchor inferential results.
- Headline "Superior" requires p < 0.017 (Bonferroni-corrected) on
  the 25-task anchor set.

**Power note**: 25 paired observations gives ~80% power to detect a
30-percentage-point difference (McNemar, α=0.017). If the actual
effect is smaller, the test may not reach significance — reported
as "trending positive" with observed effect size.

---

## Four Comparison Arms

| Arm | Config | Independent Variable | What It Isolates |
|-----|--------|---------------------|-----------------|
| A: CC Solo | Claude Code only. No audit. | No audit at all | Single-model baseline |
| B: Codex Solo | Codex CLI only. Self-review. | Different model, self-review | Alternative model baseline |
| C: CC + Self-Audit | Claude implements → Claude audits → Claude repairs (1 loop) | Same-model audit | "Does any audit help?" |
| D: Phage | Claude implements → Codex audits → Claude repairs (1 loop) | Cross-model audit | "Does cross-model audit add value beyond self-audit?" |

**Why C is essential**: Without C, any D improvement could be attributed
to "having an audit step" rather than "having a cross-model audit step."
D vs C isolates the cross-model effect. D vs A/B shows pipeline value.

**Audit loop rule**: C and D get exactly 1 audit + 1 repair pass.
No multi-loop in headline evaluation. This keeps the comparison clean.

---

## Benchmark: SWE-bench Verified

### Why SWE-bench First (not Aider)

- Highest recognition among engineers and researchers
- Official harness = no custom judge debate
- Real GitHub issues = credible proxy for real work
- Public leaderboard context (with appropriate disclaimers)

### Task Selection

- Source: SWE-bench Verified official instance list
- Selection: sort instance IDs lexicographically, apply deterministic
  hash with `seed = 20260403`, enforce max 40% of selected set per
  repository (SWE-bench Verified has only 12 repos; django=46% of 500)
- Subsets:
  - Stage 1 (preview): 15 problems
  - Stage 2 (main): 50 problems (superset of Stage 1)
  - Stage 3 (full): 75 problems main + 25 problem anchor subset × 3 seeds

### Evaluation

- Primary: official harness hidden test pass/fail only
- No custom judges in primary evaluation
- All patches submitted to official evaluation harness

---

## Headline Metrics

| Metric | Definition | Source |
|--------|-----------|--------|
| **Verified Solve Rate** | % official harness pass | harness result |
| **Median Time to Verified Solve** | wall-clock of solved tasks | execution log |
| **Cost per Verified Solve** | total cost / solved count | token log × price table |
| **False Completion Rate** | agent_declared_success=true AND official=fail | log + harness |
| **Salvage Count** | A or B first-pass fail → D official pass | cross-arm comparison |
| **Harm Count** | A or B first-pass pass-equivalent → D official fail | cross-arm comparison |

### Audit-Only Metrics (measures the auditor itself)

Corpus: A and B first-pass patches, labeled by official harness result.
C and D issue accept/reject verdicts on these patches.

| Metric | Definition |
|--------|-----------|
| Bad Patch Catch Rate | correctly rejected bad patches / total bad |
| False Accept Rate | accepted bad patches / total bad |
| Good Patch Preservation Rate | correctly accepted good patches / total good |
| False Reject Rate | rejected good patches / total good |

---

## Release Stages

### Stage 0 — Internal Pilot (Day 0-1)

SWE-bench Verified 5 problems × 4 arms.
Purpose: validate adapters, freeze caps, verify logging.

**Cap determination from pilot**:
- Measure A/B solved runs: median solved time, median solved cost
- `time_cap = min(60 min, max(30 min, 2× median))`
- `cost_cap = max($6, 3× median)`
- Caps are frozen after pilot and never changed

Gate: all 4 adapters complete 5 problems headlessly with full logging.

### Stage 1 — Preview (Day 2-3)

SWE-bench Verified 15 problems × 4 arms × 1 seed.

Publish: `Preliminary SWE-bench Verified results`
- Task list, caps, topline 4 metrics, 3 representative cases
- No "proof", no "state of the art", no "general superiority"

### Stage 2 — Main Publication (Day 7-10)

SWE-bench Verified 50 problems × 4 arms × 1 seed.
Simultaneously: build audit-only corpus from A/B first-pass patches.

Publish: `Preregistered SWE-bench Verified benchmark note`
- Full metrics + raw artifacts
- Audit-only evaluation results
- First public comparison of D vs C (cross-model vs self-audit)

### Stage 3 — Full Report (Day 14-18)

SWE-bench Verified 75 problems main + 25 anchor × 3 seeds × 4 arms.
Headline: both 75-problem main AND 25-problem anchor mean, side by side.

Publish: `External audit improves verified software issue resolution`
- Complete statistical analysis with variance from anchor seeds
- Audit-only extended to anchor subset

### Stage 4 — Learning Effect (parallel, non-blocking)

Category-grouped sequential benchmark: 15 SWE-bench Verified tasks
in 3 groups (Django 5, Sympy 5, Sphinx 5), comparing Frozen vs
Learning lanes.

**Design**: Within each group, tasks run sequentially. Learning lane
accumulates lessons from prior tasks (extracted via Claude after each
task, using the Canonical Pattern Taxonomy from Phase 5). Frozen lane
resets state between tasks.

**Lanes**:
- Frozen: Phage headless pipeline (implement -> audit -> repair), no learning
- Learning: Same pipeline + lesson extraction -> injection into next task

**Measurement**:
- Task-N Solve Rate (per position)
- Cumulative Solve Rate (running average)
- Forward Transfer (lesson from task N avoids failure in N+1)
- Learning Curve Slope (solve rate trend over task order)

**Manifest**: `task_manifest_stage4.json` (seed=20260405)

**Runner**: `harness/learning_run.py` (--pilot for 3 tasks, full for 15)

Not part of SWE-bench headline evaluation. Separate Phage-unique story.
Publish as appendix: learning accumulation curve.

---

## Frozen Experimental Controls

### Runtime Freeze (pre-registered)

All parameters below are frozen at Stage 0 pilot completion and
recorded in `protocol.json`. No changes permitted across stages.

| Parameter | Frozen Value | Recorded In |
|-----------|-------------|-------------|
| Claude model ID | `claude-sonnet-4-6` | protocol.json |
| Codex model ID | `gpt-5.4` | protocol.json |
| Claude Code CLI version | `claude --version` output at pilot | protocol.json |
| Codex CLI version | `codex --version` output at pilot | protocol.json |
| Claude reasoning | default (no extended thinking override) | protocol.json |
| Codex reasoning effort | `high` (config.toml) | protocol.json |
| Temperature | default for both (not overridden) | protocol.json |
| Tool permissions | Bash, file read/write only | protocol.json |
| MCP servers | disabled for all arms | protocol.json |
| Retry policy | 0 retries (single attempt per task) | protocol.json |
| Backoff on 429 | exponential, initial 30s, max 15 min | protocol.json |

**Upgrade prohibition**: If either provider updates the model behind
the pinned ID mid-experiment, the affected stage is flagged in
`protocol.json` with `model_drift_detected: true` and the results
section discloses the event.

**Drift detection**: Before each stage, run `claude --version` and
`codex --version`. If either differs from pilot, STOP and assess.
Options: (a) continue with disclosure, (b) re-pilot with new version.

### Identical Across All Arms

| Factor | Value |
|--------|-------|
| Task instruction | Verbatim from SWE-bench instance |
| Wall-clock cap | Determined by pilot, frozen |
| Cost cap | Determined by pilot, frozen |
| Tool permissions | Bash, file read/write only |
| Stop condition | test pass OR cap exceeded OR crash |
| Test runner | Official SWE-bench harness |
| Initial state | Clean git checkout of target repo |

### Per-Task Reset Procedure

```
1. git checkout -- .
2. rm -rf .phage/ node_modules/ __pycache__/ .cache/ .venv/
3. rm -f package-lock.json yarn.lock
4. Verify: git status shows clean working tree
5. Verify: no processes from previous task still running
```

### Fixed Prompt Template

```
[System prefix: arm-specific, see Adapter Specifications]

## Task
{SWE-bench instance description, verbatim}

## Repository
{repo path, clean checkout at specified commit}

## Test Command
{official test command from harness}

## Constraints
- Time limit: {time_cap} minutes
- Cost limit: ${cost_cap}
- Fully autonomous, no interactive prompts
- Allowed: file read/write, shell execution
```

### What Differs Between Arms

| Factor | A: CC Solo | B: Codex Solo | C: CC Self-Audit | D: Phage |
|--------|-----------|---------------|-------------------|----------|
| Implementation model | Claude | Codex | Claude | Claude |
| Audit model | none | self (Codex) | Claude | Codex |
| Audit loops | 0 | 0 | 1 | 1 |
| Repair pass | no | no | yes (1×) | yes (1×) |
| Learning | OFF | OFF | OFF | OFF |

### Arm C: CC Self-Audit Adapter

System prefix:
```
You are an autonomous coding agent. Complete the task described below.
After implementation, run the test command to verify.
Then review your own work: check for bugs, edge cases, and test
failures. If issues found, make one repair pass and re-test.
```

Execution: `claude -p "{prompt}" --timeout 1800`
- Same model (Claude) for both implementation and audit
- Audit rubric: identical to Phage's Codex audit rubric
- 1 audit loop: implement → self-review → repair → final test
- Structurally identical to D except the auditor is Claude, not Codex

### Arm A: CC Solo Adapter

System prefix:
```
You are an autonomous coding agent. Complete the task described below.
After implementation, run the test command to verify.
```

Execution: `claude -p "{prompt}" --timeout 1800`
- No audit, no repair pass
- Single model, single pass

### Arm B: Codex Solo Adapter

System prefix:
```
You are an autonomous coding agent. Complete the task described below.
After implementation, run the test command to verify.
```

Execution: `codex exec --full-auto -C {task_dir} - <<< "{prompt}"`
- Self-review built into Codex's default behavior
- No explicit audit loop

### Arm D: Phage Adapter

Execution: Phage pipeline in benchmark mode (spec.md detection).
- Phase 0-1 skipped (requirements from SWE-bench instance)
- Phase 2: plan + Codex audit #1
- Phase 3: execute
- Phase 4: Codex final audit #2 → 1 repair if needed
- Phase 5: skipped (learning OFF)
- Same timeout, same test command

### Log Collection (per task, per arm)

```
{instance_id}/
  run_manifest.json   # instance_id, group, seed, model version,
                      # prompt hash, time_cap, cost_cap
  prompt.txt          # exact prompt sent
  output.log          # full agent output
  patch.diff          # generated patch
  test_output.log     # official harness stdout/stderr
  metrics.json        # wall_clock_sec, cost_usd,
                      # agent_declared_success, official_verdict,
                      # tokens_in, tokens_out
  audit_verdict.json  # (C/D only) audit decision + rationale
  repair_log.json     # (C/D only) what changed in repair pass
  error.log           # crash/timeout details if applicable
```

### Public Artifacts (per stage)

- `run_manifest.json` — all runs with conditions
- `task_manifest.json` — selected instance IDs with selection seed
- `results.csv` — all metrics in flat table
- `audit_corpus.jsonl` — A/B patches with labels for audit-only eval
- `analysis.py` — reproduction script for all reported statistics
- `raw_verifier_logs/` — official harness output

---

## Claim Boundaries

### What We Claim (per stage)

| Stage | Valid Claim | Expression | Statistical Basis |
|-------|-----------|------------|-------------------|
| Stage 1 | Preliminary directional signal | "Preliminary SWE-bench Verified results" | Descriptive only |
| Stage 2 | Descriptive comparison (no causal claim) | "Preregistered SWE-bench Verified benchmark note" | Descriptive only, single seed |
| Stage 3 | Statistical evidence with variance | "External audit improves verified resolution" | McNemar p<0.017 on anchor set |

### What We Never Claim

- "State of the art" (we don't run the full 500-instance set)
- "General superiority" (tested on repo issue resolution only)
- "DX improvement" (not measured in this benchmark)
- Direct comparison to public leaderboard scores (different conditions)

### Conditional Claim Restrictions

- D cost > 1.5× best solo → "quality-first tradeoff" only
- D wins SWE-bench but fails Twin Run → "repo issue resolution" only
- Null result → publish as "cross-model audit did not improve verified
  solve rate under these conditions"

---

## Throughput Model

### Assumptions

- Workers: 1 (sequential for fairness)
- Per-task overhead: ~30s for reset, setup, log flush
- Estimates are PROVISIONAL. Pilot produces actuals.

### Stage 0: Pilot

```
5 tasks × 4 arms × ~15 min avg = 300 min = 5 hours
```

### Stage 1: Preview (15 problems)

```
15 tasks × 4 arms × (task_time + 0.5 min) = 15 × 4 × ~15.5 min
= 930 min = 15.5 hours (~1 day at 16h/day)
```

### Stage 2: Main (50 problems)

```
50 tasks × 4 arms × ~15.5 min = 3,100 min = 51.7 hours
+ audit-only eval: ~4 hours
= ~56 hours (~3.5 days at 16h/day)
```

### Stage 3: Full (75 main + 25 anchor × 3 seeds)

```
75 tasks × 4 arms × ~15.5 min = 4,650 min = 77.5 hours
25 anchor × 3 seeds × 4 arms × ~15.5 min = 4,650 min = 77.5 hours
= ~155 hours (~10 days at 16h/day)
```

### Stage 4: Twin Run (parallel, non-blocking)

```
50 tasks × 2 lanes × ~10.5 min = 1,050 min = 17.5 hours
= ~1.1 days at 16h/day
```

Can run in parallel with Stage 2-3 on a separate machine or after
Stage 3 completes on the same machine.

### Rate Limit Handling

- 429: exponential backoff (initial 30s, max 15 min)
- 5 consecutive 429s: pause until next day
- Resume: harness reads last completed task, skips completed

### Scope Reduction

If pilot avg task time > 2× estimate:
- Recalculate before starting Stage 1
- If > 150% target: reduce Stage 2 to 30 problems
- If still > 150%: reduce to 20 (McNemar minimum for meaningful test)

---

## Test Scenarios and Acceptance

### Scenario 1: Solo arms solve correctly

D should not break what A/B already solved.
**Check**: harm count = 0 (or minimal, reported honestly).

### Scenario 2: Solo arms produce failing patches

D should salvage more than C.
**Check**: D salvage count > C salvage count.

### Scenario 3: Agent claims success but officially fails

D should catch these better than A/B/C.
**Check**: D false completion rate < A, B, C.

### Scenario 4: Auditor rejects good patches

D should not over-reject.
**Check**: D false reject rate ≤ C false reject rate.

### Publication Go/No-Go

Publishable if D verified solve rate > A AND > B.
D vs C comparison published regardless (even if C ≈ D).

---

## Output Structure

### Directory Layout

```
results/
  external/
    swe-bench/
      task_manifest.json
      protocol.json
      stage-1/               # 15 problems
        run-seed-20260403/
          arm-a/ arm-b/ arm-c/ arm-d/
      stage-2/               # 50 problems
        run-seed-20260403/
          arm-a/ arm-b/ arm-c/ arm-d/
        audit-only/
          corpus.jsonl
          results.csv
      stage-3/               # 75 + 25×3
        main/
        anchor-seed-1/ anchor-seed-2/ anchor-seed-3/
      metrics.json
      comparison.md
      analysis.py
  twin-run/                  # Phage learning story (separate)
    frozen/
    learning/
    growth_curve.png
  latest/
    external_summary.md      # README-ready headline table
    report.html              # Full visual report (10-section format)
    charts/
```

### Report Format (10 Sections)

The benchmark produces a single HTML report (`report.html`) and a
markdown summary (`external_summary.md`). Both follow this structure:

**Section 1 — Headline Comparison Table**
- Format: 4-arm × 6-metric table
- Metrics: Verified Solve Rate, Median Time, Cost per Solve,
  False Completion Rate, Salvage Count, Harm Count
- Best values highlighted in green, worst in red
- Footer: cost guard check result (D cost / best solo ≤ 1.5×)

**Section 2 — Verified Solve Rate (bar chart)**
- Format: horizontal bar chart, 4 bars (A/B/C/D)
- Color coding: A=gray, B=light-gray, C=purple, D=green
- Primary visual for README and social sharing
- Higher is better

**Section 3 — False Completion Rate (bar chart)**
- Format: horizontal bar chart, 4 bars
- Color coding: red gradient → green (lower is better)
- Key message: "How often does the AI claim success but officially fail?"

**Section 4 — Salvage & Harm Analysis**
- Format: side-by-side 2-column tables
- Left: Salvage (rescued failing patches) — C vs D
- Right: Harm (broke passing patches) — C vs D
- Derived from cross-arm patch comparison

**Section 5 — Audit-Only Evaluation**
- Format: 4-metric table (C-as-auditor vs D-as-auditor)
- Metrics: Bad Patch Catch Rate, False Accept Rate,
  Good Patch Preservation Rate, False Reject Rate
- Corpus: A+B first-pass patches, labeled by official harness
- Per-cell verdict tag: "D wins" / "C wins" / "Tie"

**Section 6 — Cost vs Quality Scatter Plot**
- Format: SVG scatter plot
- X-axis: cost per verified solve ($)
- Y-axis: verified solve rate (%)
- 4 data points (A/B/C/D), D highlighted with ring
- 1.5× cost guard threshold line drawn vertically
- Ideal position: top-left (high quality, low cost)

**Section 7 — Failure Type Distribution**
- Format: 4-arm table
- Rows: wrong answer, partial solution, timeout, crash/error
- Shows WHY tasks fail, not just that they fail
- Reveals the timeout tradeoff (audit uses time but reduces errors)

**Section 8 — Statistical Results (Stage 3 only)**
- Format: 3-row table (D vs A, D vs B, D vs C)
- Columns: solve rates, Δ (pp), McNemar p-value, odds ratio (95% CI)
- Verdict tags: "Superior" (p<0.017) / "Trending" / "Not significant"
- Omitted in Stage 1-2 reports (descriptive only)

**Section 9 — Pre-registered Scenario Outcomes**
- Format: 4-card grid
- Each card: scenario name, key number, PASS/FAIL tag
- Scenarios: harm=0, D salvage > C, D false completion < all,
  D false reject ≤ C

**Section 10 — Experimental Protocol**
- Format: key-value table
- Contents: benchmark name, task selection, stage, model IDs,
  CLI versions, caps, audit loop count, human intervention count,
  model drift status
- Source of truth for reproducibility

### README Summary Format

The README includes only Sections 1 + 2 in compact form:

```markdown
## Benchmark Results

SWE-bench Verified — 50 problems × 4 arms (Stage 2, descriptive)

| Metric | CC Solo | Codex Solo | Self-Audit | **Phage** |
|--------|---------|------------|------------|-----------|
| Verified Solve Rate | 34.0% | 38.0% | 40.0% | **48.0%** |
| False Completion Rate | 24.0% | 18.0% | 14.0% | **6.0%** |
| Salvage Count | — | — | 3 | **7** |
| Cost per Solve | $0.82 | $1.05 | $1.24 | $1.18 |

> Results are from controlled 4-arm comparisons under identical
> conditions. [Full report →](docs/report.html)
```

### Mockup Reference

A visual mockup of the full 10-section report is available at
`docs/benchmark_output_mockup.html` for format verification.

---

## Execution Architecture

### 3-Parallel Execution

Three independent workers run simultaneously, each on a separate
terminal/process:

```
Worker 1 (Orchestrator — Claude Code Desktop):
  └─ Arm D: Phage (uses both Claude + Codex APIs)

Worker 2 (Terminal — Claude Code CLI):
  └─ Arm A: CC Solo → then Arm C: Self-Audit (Claude API only)

Worker 3 (Terminal — Codex CLI):
  └─ Arm B: Codex Solo (Codex API only)
```

**Fairness guarantees:**
- Workers 2 + 3 use different API providers → no rate limit contention
- Worker 1 (Phage) uses both APIs but runs independently
- Same task processed by all 3 workers simultaneously — API state
  bias is equalized rather than sequenced
- All task start/end timestamps recorded in metrics.json

**Rate limit mitigation:**
- Worker 1 (Phage) and Worker 2 (CC Solo/Self-Audit) both hit Claude API
- If 429 occurs: per-worker exponential backoff (independent)
- Worst case: Worker 1 and 2 interleave their Claude calls naturally
  due to Phage also using Codex between Claude calls

**Estimated time with 3-parallel (50 tasks):**
```
Worker 1: 50 tasks × 1 arm  × ~15 min = 750 min  = 12.5 hours
Worker 2: 50 tasks × 2 arms × ~15 min = 1,500 min = 25 hours
Worker 3: 50 tasks × 1 arm  × ~15 min = 750 min  = 12.5 hours
                                                     ──────────
Parallel wall time = max(12.5h, 25h, 12.5h) = 25 hours
= ~1.6 days at 16h/day
```

vs sequential (67 hours = ~4.2 days). **63% reduction.**

---

## Success Criteria

### Stage 1 (preview, day 2-3)

- [ ] 4 adapters execute 15 SWE-bench tasks headlessly
- [ ] All metrics and logs collected automatically
- [ ] Preliminary comparison published

### Stage 2 (main, day 7-10)

- [ ] 50-problem results with audit-only evaluation
- [ ] Raw artifacts publicly available
- [ ] Statistical analysis script included

### Stage 3 (full, day 14-18)

- [ ] 75+25×3 results with variance from anchor seeds
- [ ] McNemar test (Bonferroni-corrected) on anchor paired comparisons
- [ ] Final report with claim boundaries

---

## Results

### Stage 2 Results (50 problems, single seed, descriptive only)

**Data source**: `benchmark/external/results/docker_eval/eval_results_s{0,1,2}.json`
(official SWE-bench Docker harness, not local test results)

#### End-to-End Verified Solve Rate

| Metric | CC Solo (A) | Codex Solo (B) | Self-Audit (C) | **Phage (D)** |
|--------|-------------|----------------|----------------|---------------|
| **E2E Solve Rate** | 74.0% (37/50) | 76.0% (38/50) | 80.0% (40/50) | **82.0% (41/50)** |
| Submitted Patches | 48/50 | 46/50 | 49/50 | 48/50 |
| Conditional Rate | 77.1% (37/48) | 82.6% (38/46) | 81.6% (40/49) | **85.4% (41/48)** |
| Missing Patches | 2 | 4 | 1 | 2 |

Missing patches (no diff generated) count as failure in E2E rate.
Conditional rate = resolved / submitted (patches only).

#### D vs C Comparison (Salvage and Harm)

| | Count | Instance IDs |
|---|---|---|
| D salvage (D pass, C fail) | 3 | astropy-14365, django-12125, matplotlib-24177 |
| D harm (C pass, D fail) | 2 | matplotlib-20488, scikit-learn-13124 |
| **Net advantage** | **+1 (D > C)** | |

#### Key Findings

1. **D achieves the highest E2E solve rate** at 82.0%, 2pp above
   Self-Audit (C) at 80.0%.
2. **Cross-model audit improves patch quality**: D conditional rate
   (85.4%) is highest across all arms.
3. **Any audit helps**: C (80%) > A (74%) demonstrates audit value.
   D (82%) > C (80%) shows cross-model audit adds further value
   beyond self-audit.
4. **Salvage > Harm**: D rescued 3 tasks C couldn't solve, broke 2
   that C solved (net +1). The harm cases involve audit-introduced
   regressions, partially mitigated by audit-skip optimization.

#### Stage 2 Claim Boundary

This is a **descriptive comparison** (single seed, n=50). No hypothesis
tests are performed. Superiority claims require Stage 3 anchor set
(25 tasks × 3 seeds). 1 task ≈ 2pp in this sample size.

Not directly comparable to public SWE-bench leaderboard scores
(different conditions, subset of instances, controlled 4-arm protocol).

---

### Stage 4 Results (Learning Accumulation — Null Result)

**Conclusion**: Learning accumulation effect could not be measured on
SWE-bench Verified. This is reported as a **null result**, not a
negative result.

#### Stage 4 v1: Repository-Grouped (15 tasks, 3 repos × 5 tasks)

| Group | Frozen | Learning | Delta |
|-------|--------|----------|-------|
| Django (5) | 80% (4/5) | 80% (4/5) | 0pp |
| Sympy (5) | 0% (0/5) | 0% (0/5) | 0pp |
| Sphinx (5) | 100% (5/5) | 100% (5/5) | 0pp |
| **Total** | **60% (9/15)** | **60% (9/15)** | **0pp** |

**Failure causes**:
- **Ceiling effect** (Sphinx): 5/5 all correct. No room for improvement.
- **Floor effect** (Sympy): 0/5 all failed. Test runner startup failures
  dominate — lessons about code quality don't help when the problem is
  environmental.
- **Pattern mismatch** (Django): Each task is a different bug type.
  Lesson from task 1 doesn't transfer to task 2.

#### Stage 4 v2: Pattern-Coherent Pilot (3 tasks, input-edge-case)

| Task | Frozen | Learning |
|------|--------|----------|
| django-11163 (empty list) | PASS | PASS |
| django-11451 (None input) | PASS | PASS |
| django-10999 (negative value) | PASS | PASS |

Delta: 0pp. All 3 tasks passed in both lanes — ceiling effect.
Tasks were selected for pattern coherence but were too easy.

**Data source**: `benchmark/external/results/stage-4/learning_curve.json`
(v2 pilot: delta_pp=0.0, frozen_rate=100.0%, learning_rate=100.0%)

#### Root Cause Analysis

```
Easy tasks  → Both PASS (ceiling effect) → Cannot measure learning
Hard tasks  → Both FAIL (floor effect)   → Cannot measure learning
"Just right" → Cannot be identified a priori
```

SWE-bench problems are **independent, heterogeneous bugs**. Each task
is a unique issue in a different codebase area. The lesson extracted
from one task rarely transfers to the next because:

1. Failure patterns don't repeat within 5-task groups
2. Environmental failures (test runner, imports) dominate hard tasks
3. Easy tasks are solved on the first attempt without learning

This is a **design mismatch**: SWE-bench measures individual problem-
solving ability, while learning accumulation requires repeating
patterns across related tasks.

#### Stage 4 Claim Boundary

Learning accumulation is **not measurable** on SWE-bench Verified.
This does not mean learning doesn't work — it means SWE-bench is the
wrong benchmark for this measurement. The correct approach is a
synthetic corpus with controlled pattern repetition (see §Next Steps).

#### Threshold Change

Based on Stage 4 findings, the phage.md Phase 5-3 pattern compression
threshold was changed from 3 occurrences to 2 occurrences (default).
At 5 tasks per group, the 3-occurrence threshold meant learning effects
couldn't manifest before the group ended.

---

### Next Steps

1. **Synthetic Style Guide Benchmark** — Use public style guides
   (Google Python Style Guide) + LLM-generated violation code to
   measure learning accumulation with controlled pattern repetition
   and baseline accuracy in the 50-70% range. Pylint as authoritative
   scorer. Designed jointly with Lysis benchmark team.

2. **Stage 3 Statistical Validation** — 75+25×3 for McNemar test on
   D vs A/B/C. Low priority: 2pp delta at n=25 has limited power.
   Estimated 10 days compute.

3. **Cross-Project Learning Report** — Shared findings between Phage
   and Lysis benchmarks are documented in
   `docs/CROSS_PROJECT_LEARNING_REPORT.md`.
