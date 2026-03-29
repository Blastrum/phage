# Codex CLI Reviewer

Reviewer implementation using [Codex CLI](https://github.com/openai/codex)
(OpenAI).

> **Status: In progress.** The review prompt is a placeholder. Full
> implementation arrives in Chunk 3.

## Planned setup

1. Install Codex CLI: `npm install -g @openai/codex`
2. Set your OpenAI API key: `export OPENAI_API_KEY=...`
3. The benchmark runner will invoke Codex via `codex exec`

## Planned behavior

TwoPass will call Codex CLI at exactly two points per task:

1. **Plan audit** (after Phase 2): Reviews the implementation plan
2. **Final audit** (after Phase 4): Reviews the completed output

Each call will send:
- The plan or output to review
- The task's quality checklist (rubric)
- Instructions to return a structured verdict

## Verdict format (planned)

Codex will return:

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
| `review-prompt.md` present | Placeholder (Chunk 3) |
| Accepts plan or output | Planned |
| Accepts rubric | Planned |
| Returns verdict | Planned |
| Returns findings list | Planned |
| Returns confidence | Planned |

## Invocation method (planned)

TwoPass will call Codex via `codex exec` through Bash, not through MCP
tools. This is the verified safe execution path.

```bash
codex exec "Review the following plan against this rubric: ..."
```
