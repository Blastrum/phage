# Claude Code Adapter

Worker adapter for [Claude Code](https://claude.ai/code) (Anthropic).

## Setup

1. Install Claude Code
2. Copy the public skill to your Claude Code commands directory:
   ```bash
   cp phage.md ~/.claude/commands/
   ```
3. Run `/phage` inside Claude Code to start a task

## Files

| File | Purpose | Status |
|------|---------|--------|
| `phage.md` | Public command `/phage` — learning enabled (default) | Implemented |
| `phage-frozen.md` | Internal benchmark adapter — learning disabled (not a public command) | Implemented |
| `templates/` | Shared templates for requirements and criteria | Planned |

## How it works

The public skill (`phage.md`) implements the 6-phase Phage pipeline
with cross-project learning enabled:

- **Phase 2**: Reads accumulated lessons from the run's shared state
- **Phase 5**: Appends new lessons learned from this execution

The frozen variant (`phage-frozen.md`) is used only by the benchmark
runner for controlled comparisons. It skips Phase 2 reads and Phase 5
writes, producing a zero-knowledge baseline.

## Adapter contract compliance

| Requirement | Status |
|-------------|--------|
| `phage.md` present | Yes |
| Learning reads from shared state | Yes |
| Learning writes to shared state | Yes |
| Pattern compression at 3x | Yes |
| Frozen variant for benchmarks | Yes (optional, internal) |
