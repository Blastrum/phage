# Twin Run Benchmark

See [docs/BENCHMARK_SPEC.md](../docs/BENCHMARK_SPEC.md) for the full
specification.

## Quick start

```bash
# Preflight: validate setup with Task 1 only
python preflight.py

# Full run: all tasks, both lanes
python run.py

# Growth benchmark: validate manifest and schedule
python run_growth.py --validate-only

# Growth benchmark: run pilot or a foreground block
python run_growth.py --run-id growth-pilot-v1 --pilot
python run_growth.py --run-id growth-v1 --block 1

# External anchor PoC: one-task BigCodeBench gate
python run_bigcodebench_poc.py --run-id bigcodebench-poc-v1
```

## Tasks

| # | Task | Directory |
|---|------|-----------|
| 1 | Landing Page Fix | `tasks/task-1-landing-page/` |
| 2 | Dashboard Builder | `tasks/task-2-dashboard/` |
| 3 | CLI Report Tool | `tasks/task-3-cli-report/` |
| 4 | Form Validator | `tasks/task-4-form-validator/` |
| 5 | Mini Game Polish | `tasks/task-5-mini-game/` |
| 6 | Config Sanitizer | `tasks/task-6-config-sanitizer/` |

## Results

Output goes to `../results/runs/<timestamp>/`.
Curated snapshots are published to `../results/latest/`.

Growth campaign outputs live under `../results/runs/<run-id>/`.
Canonical aggregate evidence is written to
`../results/evidence/100-run-growth.json`.
BigCodeBench PoC evidence is written to
`../results/evidence/bigcodebench-poc.json`.
Current growth-campaign progress is summarized in
`../docs/GROWTH_STATUS.md`.
