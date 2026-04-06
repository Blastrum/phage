# Phage — SWE-bench Verified Benchmark Summary

Stage 2: 50 problems × 4 arms × 1 seed — Descriptive only

## End-to-End Verified Solve Rate

| Metric | CC Solo (A) | Codex Solo (B) | Self-Audit (C) | **Phage (D)** |
|--------|-------------|----------------|----------------|---------------|
| **E2E Solve Rate** | 74.0% (37/50) | 76.0% (38/50) | 80.0% (40/50) | **82.0% (41/50)** |
| Submitted Patches | 48/50 | 46/50 | 49/50 | 48/50 |
| Conditional Rate | 77.1% | 82.6% | 81.6% | 85.4% |
| Missing Patches | 2 | 4 | 1 | 2 |

## D vs C Comparison

| | Count | Tasks |
|---|---|---|
| D salvage (D pass, C fail) | 3 | astropy-14365, django-12125, matplotlib-24177 |
| D harm (C pass, D fail) | 2 | matplotlib-20488, scikit-learn-13124 |
| Net advantage | **+1 (D > C)** | |

## Key Findings

1. **Phage (D) achieves the highest E2E solve rate** at 82.0%, 2pp above Self-Audit (C)
2. **Cross-model audit improves patch quality**: D conditional rate (85.4%) is highest
3. **Audit adds value over solo**: C (80%) > A (74%) shows audit itself helps; D (82%) > C (80%) shows cross-model audit adds further value
4. **Salvage > Harm**: D rescued 3 tasks C couldn't solve, broke 2 that C solved (net +1)

## Stage 4: Learning Accumulation (Null Result)

Learning accumulation could not be measured on SWE-bench Verified.
Two variants tested (v1: 15 tasks repo-grouped, v2: 3 tasks pattern-
coherent) both produced delta=0pp due to ceiling/floor effects and
task independence.

SWE-bench problems are independent, heterogeneous bugs — lessons from
one task rarely transfer to the next. This is a design mismatch, not
evidence against learning. A synthetic corpus benchmark with controlled
pattern repetition is planned as the correct measurement approach.

See `docs/BENCHMARK_EXTERNAL.md` §Stage 4 Results for full analysis.

## Next Steps

- **Synthetic Style Guide Benchmark**: Measure learning accumulation
  using public style guides + LLM-generated violation code (baseline
  50-70%, pylint scoring). Joint design with Lysis benchmark team.
- **Stage 3**: Statistical validation (75+25×3, McNemar). Low priority.

## Disclaimers

- Stage 2 is descriptive only (single seed, n=50). No hypothesis tests.
- Stage 4 is a null result — learning unmeasurable on SWE-bench.
- Not directly comparable to public SWE-bench leaderboard scores.
- Superiority claims require Stage 3 anchor set (25 tasks × 3 seeds).
- 1 task ≈ 2pp in this sample.
