# Public Release Checklist

This checklist is for the completion-engine release of `Phage`.

## Canonical repo

- GitHub: `Blastrum/phage`
- Product branch: release candidate after completion-engine rewrite

## Public message alignment

- [ ] README hero reflects completion-first positioning
- [ ] Public docs no longer require Codex CLI
- [ ] Public adapter docs describe `/phage` and `watcher`
- [ ] Benchmark and reviewer materials are clearly marked internal/research

## Public product checks

- [ ] Public `/phage` path produces completion artifacts
- [ ] `watcher` mode is documented
- [ ] Finish report clearly states what changed, what was verified, and what remains
- [ ] Safety boundaries are visible in docs

## Repo hygiene

- [ ] Privacy scan passes
- [ ] No public-facing docs present Codex reviewer as a prerequisite
- [ ] No public-facing docs present Twin Run as the hero workflow
- [ ] Research assets remain available without confusing the public path

## Release order

1. Align public docs and adapter behavior
2. Validate public `/phage` flow
3. Recheck privacy and repo hygiene
4. Publish public completion-engine release
