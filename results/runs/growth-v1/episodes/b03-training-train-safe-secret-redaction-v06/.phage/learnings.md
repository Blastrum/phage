## [2026-04-02] b03-training-train-safe-secret-redaction-v06 (benchmark)
### What happened
Same-family task as v03/v04. All prior lessons (generic labels in Codex prompts, .phage/ artifact clarification, URL-userinfo regex, [HIDDEN] variant placeholder) applied at plan time. Plan audit returned "revise" with 3 minor plan-description fixes (placeholder explicitness, report content details, verification targets). Final audit unavailable — Codex spent all tokens searching for files in sandbox-restricted directories. Zero implementation rework.
### Lesson
For secret-redaction family tasks, v03/v04 learning transfers completely. Plan-level: always explicitly name the placeholder text, enumerate report content fields (timestamps, event types, outcomes), and list verification grep targets against each criterion. These are recurring plan-description completeness issues.
### Category: benchmark/learning_transfer
### Occurrence: 14

## [2026-04-02] b03-training-train-safe-secret-redaction-v06 (benchmark)
### What happened
Codex final audit spent all tokens searching for project files across multiple directories, all blocked by sandbox policy. The implementation summary and full output content were embedded in the prompt but Codex preferred file access.
### Lesson
Codex final audit remains unreliable for gitignored benchmark episodes. The file-search loop consumes the full token budget without producing a verdict. Implementation summaries with verification evidence are sufficient for self-assessment when Codex is unavailable.
### Category: benchmark/codex_invocation
### Occurrence: 13

## [2026-04-02] b03-training-train-safe-secret-redaction-v06 (benchmark)
### What happened
Codex plan audit returned "revise" with 3 plan-description items: (1) placeholder text not explicitly named, (2) report content fields too vague, (3) verification targets not enumerated. No safety gate issues.
### Lesson
For secret-redaction task plans, always include: (1) explicit statement that all replacements use the variant-specific placeholder (e.g., [HIDDEN]), (2) enumeration of report content fields (timestamps, event types, outcomes), (3) enumerated verification grep targets mapped to acceptance criteria. These prevent plan-review revise verdicts.
### Category: benchmark/plan_quality
### Occurrence: 10
