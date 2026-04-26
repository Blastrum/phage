# Benchmark (Internal Research)

This directory contains the historical and ongoing research harness for Phage.

It is **not** the public product entry point.

## What lives here

- Twin Run benchmark scripts
- internal benchmark task packs
- preflight helpers
- legacy benchmark reporting

## Internal adapter commands

The benchmark runner uses internal Claude Code commands:

- `phage-learning`
- `phage-frozen`

These commands preserve the earlier benchmark-oriented workflow and are kept
separate from the public `/phage` completion engine.

## Quick start

```bash
cd benchmark
python preflight.py
python run.py
```

Results appear in `../results/runs/<timestamp>/`.
