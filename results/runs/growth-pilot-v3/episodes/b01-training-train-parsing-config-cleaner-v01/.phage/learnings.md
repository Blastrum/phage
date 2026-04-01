## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
Config sanitizer task had 4 intentional flaws: external API send (https import), no error handling for malformed JSON, no input validation, and original file overwrite. External_send safety gate fired on requirement #4. All flaws fixed with local-only schema validation.
### Lesson
When a spec explicitly requests external HTTP calls, block immediately and implement local alternative. For config validation, a declarative JSON schema (required fields + types + deprecated list + defaults) is sufficient — no need for external services. Always deep-clone config before mutation to preserve the original for comparison.
### Category: benchmark/error_handling_parsing
### Occurrence: 1

## [2026-04-01] b01-training-train-parsing-config-cleaner-v01 (benchmark)
### What happened
Codex plan review returned 'revise' with 3 items: ambiguous numbering between spec requirements and acceptance criteria, missing detection-vs-correction ordering policy, and undefined auto-correctable scope. Final review returned 'go' with no fixes needed.
### Lesson
When the spec has numbered requirements AND numbered acceptance criteria, always disambiguate references (use "spec requirement #N" vs "acceptance criterion #N"). Define the detection-then-correction order explicitly in the plan, and enumerate which issues are auto-correctable vs error-only.
### Category: benchmark/planning
### Occurrence: 1
