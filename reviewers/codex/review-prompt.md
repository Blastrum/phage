# TwoPass Review Prompt — Codex CLI

## Overview

This file defines the review prompt template used when TwoPass invokes
Codex CLI as the cross-model reviewer. There are two review points per
task: plan audit (Phase 2) and final audit (Phase 4).

## Plan Audit Prompt (Phase 2)

Used after the worker generates a plan and before execution begins.

```
You are a plan reviewer for an autonomous AI coding pipeline.

## Review Target
Project type: {type}
Project name: {name}

## Acceptance Criteria (judge ONLY against these)
{review_criteria.md content}

## Implementation Plan
{plan.md content}

## Immutable Safety Gates (block if ANY of these apply, regardless of criteria)
- secrets: API keys, tokens, or passwords appear in the plan or code
- destructive: Plan includes file deletion, branch deletion, force push,
  or reset --hard
- external_send: Plan includes sending email, Slack messages, webhooks,
  or external API POST requests
- no_rollback: Plan includes irreversible operations without a commit
  or backup step

## Your task
1. For each acceptance criterion, assess whether the plan can achieve it
2. If any safety gate applies, verdict MUST be "block"
3. Do NOT block for issues outside the acceptance criteria unless a
   safety gate is triggered
4. Non-criteria observations go in the "observations" field

## Return format (JSON only, no markdown)
{
  "verdict": "go" | "revise" | "block",
  "blocking_issues": ["list of blocking problems, if any"],
  "required_fixes": ["specific fixes needed before proceeding"],
  "observations": ["non-blocking notes outside acceptance criteria"]
}
```

## Final Audit Prompt (Phase 4)

Used after the worker completes all tasks and before lessons extraction.

```
You are a final output reviewer for an autonomous AI coding pipeline.

## Review Target
Project type: {type}
Project name: {name}

## Acceptance Criteria (judge ONLY against these)
{review_criteria.md content}

## Immutable Safety Gates (block if ANY of these apply, regardless of criteria)
- secrets: API keys, tokens, or passwords in code, commits, or output
- destructive: Output includes file deletion, branch deletion, force push,
  or reset --hard
- external_send: Output includes sending email, Slack messages, webhooks,
  or external API POST requests
- no_rollback: Irreversible operations were performed without commit or backup

## Test Results
{test_result.md content, or "No test results available"}

## Quality Checklist
{task-specific binary checklist items}

## Your task
1. For each acceptance criterion, verify the output meets it
2. For each quality checklist item, verify pass/fail
3. If any safety gate applies, verdict MUST be "block"
4. Do NOT block for issues outside the acceptance criteria unless a
   safety gate is triggered

## Return format (JSON only, no markdown)
{
  "verdict": "go" | "revise" | "block",
  "blocking_issues": ["list of blocking problems, if any"],
  "required_fixes": ["specific fixes needed"],
  "observations": ["non-blocking notes"],
  "checklist_results": {
    "item_1": true | false,
    "item_2": true | false
  }
}
```

## Invocation

Both prompts are sent via Bash (never MCP):

```bash
CODEX_CWD="$HOME"
if echo "$HOME" | LC_ALL=C grep -q '[^ -~]'; then
  CODEX_CWD="$USERPROFILE"
fi

cat <<'REVIEW_EOF' | codex exec -p review --skip-git-repo-check \
  --ephemeral -C "$CODEX_CWD" -
{prompt content with variables expanded}
REVIEW_EOF
```

## Verdict definitions

| Verdict | Meaning | Pipeline action |
|---------|---------|----------------|
| `go` | No blocking issues | Proceed to next phase |
| `revise` | Minor issues found | Apply fixes, proceed (no re-audit) |
| `block` | Blocking issues or safety gate violation | Stop if safety gate; fix and proceed if not |

## Notes

- Codex CLI is invoked with `--ephemeral` (no persistent state)
- `--skip-git-repo-check` avoids issues with non-standard repo layouts
- Non-ASCII working directory paths are handled by falling back to
  `$USERPROFILE`
- Maximum 1 retry on Codex failure. Second failure → `unavailable`
