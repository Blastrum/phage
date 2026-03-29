# Case Study: Recursive Self-Improvement

> TwoPass improved its own learning system using TwoPass.
> This documents how and why.

## Background

A solo practitioner built TwoPass to automate the repetitive workflow
of creating AI tools: brainstorm, define requirements, plan, implement,
review, extract lessons. Six steps, manually orchestrated every time.

TwoPass automates this pipeline with two key additions: cross-model
auditing (a different AI reviews the work) and immutable safety gates
(hard stops that fire regardless of task specs).

## The problem

After the initial implementation, two issues emerged in the learning
system:

1. **Lessons had no structure.** There was no way to distinguish a
   one-time observation from a recurring pattern.
2. **Frequency was ignored.** A lesson that appeared 5 times had no
   more weight than one that appeared once.

> **Note on scope:** The internal prototype that inspired this case study
> used global cross-project learning. TwoPass v1 ships with run-scoped
> learning (accumulation within a single benchmark run). The 3-layer
> architecture described below is designed to support both scopes — v1
> validates it at run scope, with cross-project persistence planned for v2.

## The recursive step

The improvement to the learning system was itself a TwoPass project.
TwoPass was used to improve TwoPass.

```
Input:  "Upgrade the learning system to a 3-layer architecture"
Tool:   TwoPass (the same pipeline being improved)
Output: Improved TwoPass with structured learning (3-layer architecture),
        pattern compression, and rule promotion
```

## Research

Before designing the upgrade, existing approaches to AI agent memory
were surveyed:

| System | Key idea |
|--------|----------|
| Mem0 | Importance scoring + automatic forgetting |
| Vestige | Spaced repetition (Anki-style) + prediction error gating |
| DreamContext | Sleep consolidation cycles (REM-inspired) |
| ACE | Generator → Reflector → Curator (3-role evolution) |

Finding: The existing system already contained analogs to most of these
patterns. The missing piece was **automatic pattern compression and
rule promotion**.

## The 3-layer architecture

### Layer 1: Episodes

Raw lessons from each task. In v1, stored within a single benchmark
run. The architecture supports global storage in future versions.

Example: "Codex blocks on destructive operations. Document expected
destructive ops in the requirements phase."

### Layer 2: Patterns

When the same category of lesson appears 3+ times, episodes are
automatically compressed into a pattern.

Example: "Input validation is frequently missed on first implementation.
Always include validation as an explicit task."

### Layer 3: Rule promotion

When a pattern reaches 5+ occurrences, TwoPass proposes promoting it
to a permanent rule. **Human approval is required** — the system never
auto-promotes.

## Cross-model audit results

| Audit point | Verdict | Notes |
|-------------|---------|-------|
| Plan audit | go | No destructive operations (config change only) |
| Final audit | go | All acceptance criteria met |

The plan audit passed on the first attempt. In contrast, an earlier
project (a file cleanup tool) was blocked twice for destructive
operations — demonstrating that the safety gates discriminate correctly
between dangerous and safe changes.

## Results

| Metric | Value |
|--------|-------|
| Acceptance tests | 16/16 passed |
| Production runs before this case study | 2 |
| Codex audits (total across all runs) | 4 (2 plan + 2 final) |
| Codex blocks | 2 (both on destructive file cleanup, expected) |
| Lessons recorded (day 1) | 2 |
| Patterns formed | 0 (threshold not yet reached) |
| Time: design through 2 projects | ~3 hours |

## Cognitive science mapping

The 3-layer architecture maps to established models of human memory:

| TwoPass component | Cognitive analog |
|-------------------|-----------------|
| Phase 0 (brainstorm) | Prefrontal cortex (goal setting) |
| Phase 2/4 (cross-model audit) | External auditor + amygdala (safety check) |
| Phase 5 (lessons) | Hippocampus (episodic memory formation) |
| Pattern compression | REM sleep consolidation |
| Rule promotion | Long-term semantic memory |
| Safety gates | Spinal reflexes (involuntary safety stops) |

## Key takeaway

The most interesting finding was not the architecture itself, but the
fact that **the tool could improve itself safely**. The safety gates
ensured that a config-only change passed cleanly, while a destructive
change (in a different project) was correctly blocked. The cross-model
audit provided independent verification at both stages.

This is what "recursive self-improvement with human oversight" looks
like in practice: the system proposes changes, a different AI reviews
them, safety gates enforce hard limits, and a human approves the final
result.
