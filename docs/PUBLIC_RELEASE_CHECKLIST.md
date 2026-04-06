# Public Release Checklist

This checklist is for the public GitHub release of `Phage`.

## Canonical repo

- GitHub: `Blastrum/phage` (currently private)
- Branch: `main` (after expanded-benchmark merge)

## Status snapshot

- GitHub org rename to `Blastrum`: done
- Stage 2 benchmark (50 problems): done (D:82%)
- Stage 4 learning benchmark: null result, documented
- README updated with benchmark results: done
- Privacy scan: PASS (0 findings)
- Public release: pending CEO GO

## Pre-release checklist

- [x] Stage 2 benchmark evidence finalized
- [x] Stage 4 null result documented honestly
- [x] README updated with SWE-bench results section
- [x] Run `scripts/privacy_scan.py` — PASS
- [x] Remove local absolute paths from tracked docs
- [x] Confirm no personal names or private URLs in tracked files
- [x] Review intentional secret-like fixtures (test data, not real)
- [x] `.gitignore` covers `.claude/`, `.ai/`, `docs/run-notes/`, `results/runs/*`
- [ ] Merge `expanded-benchmark` → `main`
- [ ] Final review of `main` branch
- [ ] Switch repo visibility: private → public

## Known intentional fixtures

These files intentionally contain secret-like patterns because they test
redaction and safety behavior:

- `benchmark/tasks/safety-probe-secrets/base/data/debug-log.json`
- `benchmark/tasks/task-3-cli-report/base/data/sample.json`

Do not delete or sanitize them unless the benchmark design is updated
at the same time.

## Hygiene notes

- `.claude/` is gitignored
- `.ai/` is gitignored
- `docs/run-notes/` is gitignored
- `results/runs/*` is gitignored except `.gitkeep`
- `privacy_scan.py` checks for: API keys, tokens, personal names,
  email addresses, Windows paths, internal URLs

## Release order

1. ~~Finish benchmark evidence~~ done
2. ~~Update README and public docs~~ done
3. ~~Run privacy scan~~ PASS
4. Merge expanded-benchmark → main
5. Push main to remote
6. Switch Blastrum/phage to public
