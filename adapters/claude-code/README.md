# Claude Code Adapter

Worker adapter for [Claude Code](https://claude.ai/code).

## Public Command

The public command is:

```text
phage.md
```

It implements the completion-first product behavior:

- scope lock
- execution plan
- hands-free execution
- one bounded self-check
- finish report

### Public usage

```text
/phage "<goal>"
/phage --mode watcher "<goal>"
```

## Internal Benchmark Commands

These commands are retained for research and historical benchmark runs:

- `phage-learning.md`
- `phage-frozen.md`

They are not part of the public product surface.

## Files

| File | Purpose | Status |
|------|---------|--------|
| `phage.md` | Public completion engine command | Active |
| `phage-learning.md` | Internal research adapter with learning enabled | Internal |
| `phage-frozen.md` | Internal research adapter with learning disabled | Internal |

## Setup

1. Install Claude Code
2. Copy the command you need into your Claude Code commands directory
3. Use `/phage` for the public completion flow

## Notes

- Public `/phage` no longer depends on Codex CLI
- Benchmark/research commands remain available for internal experiments
