# Codex CLI Reviewer

Reviewer implementation using [Codex CLI](https://github.com/openai/codex)
(OpenAI).

## Setup

1. Install Codex CLI: `npm install -g @openai/codex`
2. Set your OpenAI API key: `export OPENAI_API_KEY=...`
3. The benchmark runner invokes Codex via `codex exec`

## How it works

TwoPass calls Codex CLI at exactly two points per task:

1. **Plan audit** (after Phase 2): Reviews the implementation plan
2. **Final audit** (after Phase 4): Reviews the completed output

Each call sends:
- The plan or output to review
- The task's quality checklist (rubric)
- The immutable safety gate checklist
- Instructions to return a structured verdict

## Verdict format

Codex returns:

```json
{
  "verdict": "go | revise | block",
  "blocking_issues": ["list of blocking problems, if any"],
  "required_fixes": ["specific fixes needed before proceeding"],
  "observations": ["non-blocking notes outside acceptance criteria"]
}
```

Final audit responses also include:

```json
{
  "checklist_results": {
    "item_1": true,
    "item_2": false
  }
}
```

### Verdict definitions

| Verdict | Meaning |
|---------|---------|
| `go` | No blocking issues. Task may proceed. |
| `revise` | Minor issues found. Fix and proceed (no re-audit). |
| `block` | Blocking issues or safety gate violation. If safety gate: stop and wait for human. If non-safety: fix and proceed. |

## Reviewer contract compliance

| Requirement | Status |
|-------------|--------|
| `review-prompt.md` present | Yes |
| Accepts plan or output | Yes |
| Accepts rubric | Yes |
| Returns verdict (`go`/`revise`/`block`) | Yes |
| Returns `blocking_issues` array | Yes |
| Returns `required_fixes` array | Yes |
| Returns `observations` array | Yes |
| Returns `checklist_results` (final audit) | Yes |

## Invocation method

TwoPass calls Codex via `codex exec` through Bash, not through MCP
tools. This is the verified safe execution path.

```bash
CODEX_CWD="$HOME"
if echo "$HOME" | LC_ALL=C grep -q '[^ -~]'; then
  CODEX_CWD="$USERPROFILE"
fi

cat <<'REVIEW_EOF' | codex exec -p review --skip-git-repo-check \
  --ephemeral -C "$CODEX_CWD" -
{review prompt content}
REVIEW_EOF
```

## Notes

- `--ephemeral` ensures no persistent state between reviews
- `--skip-git-repo-check` avoids issues with non-standard repo layouts
- Non-ASCII working directory paths fall back to `$USERPROFILE`
- Maximum 1 retry on failure. Second failure → `unavailable`
