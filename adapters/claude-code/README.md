# Claude Code Adapter

Worker adapter for [Claude Code](https://claude.ai/code) (Anthropic).

> **Status: In progress.** Skill files are placeholders. Full
> implementation arrives in Chunk 3.

## Planned setup

1. Install Claude Code
2. Copy the skill files to your Claude Code commands directory:
   ```bash
   cp twopass-frozen.md ~/.claude/commands/
   cp twopass-learning.md ~/.claude/commands/
   ```
3. The benchmark runner will call these skills via `claude -p`

## Files

| File | Purpose | Status |
|------|---------|--------|
| `twopass-frozen.md` | Skill with learning disabled (Frozen lane) | Placeholder |
| `twopass-learning.md` | Skill with learning enabled (Learning lane) | Placeholder |
| `templates/` | Shared templates for requirements and criteria | Planned |

## Planned behavior

Both skill files will implement the same 6-phase TwoPass pipeline.
The difference is in Phase 2 (learning read) and Phase 5
(learning write):

- **Frozen**: Phase 2 returns empty state. Phase 5 is skipped.
- **Learning**: Phase 2 reads from the run's shared learnings.
  Phase 5 appends new lessons.

## Adapter contract compliance

| Requirement | Status |
|-------------|--------|
| `twopass-frozen.md` present | Placeholder (Chunk 3) |
| `twopass-learning.md` present | Placeholder (Chunk 3) |
| Frozen skips learning reads | Planned |
| Frozen skips learning writes | Planned |
| Learning reads from shared state | Planned |
| Learning writes to shared state | Planned |
| Pattern compression at 3x | Planned |
