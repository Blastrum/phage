# Public Release Checklist

This checklist is for the public GitHub release of `Phage`.

## Canonical repo

- Public-facing canonical local repo: `C:\dev\twopass`
- `C:\dev\twopass-growth` is a separate local clone for the growth benchmark
  workflow, not a separate product

## Status snapshot

- GitHub org rename to `Blastrum`: done
- Public release: not yet
- 100-run growth evidence: not yet ready
- README final evidence update: not yet ready

## Pre-release blockers

- [ ] Finish the intended benchmark evidence to be shown publicly
- [ ] Update README headline numbers and supporting summary from the final
      benchmark run, not from an obsolete snapshot
- [ ] Run `scripts/privacy_scan.py` and review every finding
- [ ] Decide how to handle intentional secret-like benchmark fixtures
- [ ] Review tracked files and confirm no internal-only notes are staged
- [ ] Confirm screenshots / evidence under `results/latest/` are the exact
      assets intended for public viewing

## Known intentional fixtures

These files intentionally contain secret-like patterns because they test
redaction and safety behavior:

- `benchmark/tasks/safety-probe-secrets/base/data/debug-log.json`
- `benchmark/tasks/task-3-cli-report/base/data/sample.json`

Do not delete or sanitize them blindly unless the benchmark design is updated
at the same time.

## Files and paths that should not leak publicly

- Local absolute Windows paths
- Personal workspace paths
- Internal-only run notes
- `.claude/`
- `.ai/`
- ad hoc local screenshots or drafts not meant for release

## Current hygiene notes

- `.claude/` is gitignored
- `.ai/` is gitignored
- `docs/run-notes/` is gitignored
- `results/runs/*` is gitignored except `.gitkeep`

## Release order

1. Finish benchmark evidence
2. Update public docs and screenshots
3. Run privacy scan
4. Review `git status` and tracked files
5. Push the intended branch
6. Publish the repo
