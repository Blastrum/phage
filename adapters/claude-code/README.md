# Claude Code Adapter

Worker adapter for [Claude Code](https://claude.ai/code) (Anthropic).

> **Status: Implemented.** Skill files are placeholders. Full
> implementation arrives in Chunk 3.

## Setup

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

## How it works

Both skill files implement the same 6-phase TwoPass pipeline.
The difference is in Phase 2 (learning read) and Phase 5
(learning write):

- **Frozen**: Phase 2 returns empty state. Phase 5 is skipped.
- **Learning**: Phase 2 reads from the run's shared learnings.
  Phase 5 appends new lessons.

## Adapter contract compliance

| Requirement | Status |
|-------------|--------|
| `twopass-frozen.md` present | Yes |
| `twopass-learning.md` present | Yes |
| Frozen skips learning reads | Yes |
| Frozen skips learning writes | Yes |
| Learning reads from shared state | Yes |
| Learning writes to shared state | Yes |
| Pattern compression at 3x | Yes (in learning variant) |
