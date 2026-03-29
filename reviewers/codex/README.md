# Codex CLI Reviewer

Reviewer implementation using [Codex CLI](https://github.com/openai/codex)
(OpenAI).

> **Status: Implemented.** The review prompt is a placeholder. Full
> implementation arrives in Chunk 3.

## Setup

1. Install Codex CLI: `npm install -g @openai/codex`
2. Set your OpenAI API key: `export OPENAI_API_KEY=...`
3. The benchmark runner will invoke Codex via `codex exec`

## How it works

TwoPass calls Codex CLI at exactly two points per task:

1. **Plan audit** (after Phase 2): Reviews the implementation plan
2. **Final audit** (after Phase 4): Reviews the completed output

Each call sends:
- The plan or output to review
- The task's quality checklist (rubric)
- Instructions to return a structured verdict

## Verdict format

Codex returns:

```json
{
  "verdict": "go" | "block",
  "findings": [
    {
      "severity": "P1" | "P2",
      "description": "...",
      "file": "...",
      "suggestion": "..."
    }
  ],
  "confidence": "high" | "medium" | "low"
}
```

- `go`: No blocking issues found. Task may proceed.
- `block`: Blocking issues found. Task must address findings before
  proceeding.

## Reviewer contract compliance

| Requirement | Status |
|-------------|--------|
| `review-prompt.md` present | Yes |
| Accepts plan or output | Yes |
| Accepts rubric | Yes |
| Returns verdict | Yes |
| Returns findings list | Yes |
| Returns confidence | Yes |

## Invocation method

TwoPass calls Codex via `codex exec` through Bash, not through MCP
tools. This is the verified safe execution path.

```bash
codex exec "Review the following plan against this rubric: ..."
```
