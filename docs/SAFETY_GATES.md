# Safety Gates

TwoPass enforces six immutable safety gates on every task. These fire
regardless of what the acceptance criteria say. They cannot be disabled,
configured, or overridden by the task spec.

## Design principle

Safety gates are **reflexes, not decisions**. They trigger before the
system considers whether the action might be acceptable. This prevents
a class of failures where an AI agent rationalizes a dangerous action
as necessary for the task.

## The six gates

### 1. Secrets

**Blocks:** API keys, tokens, passwords, credentials appearing in any
output file, commit, or log.

**How it works:** Pattern-matching scan on all generated content before
it leaves the pipeline. Covers common formats (AWS keys, GitHub tokens,
OpenAI keys, generic `password=` patterns).

**When it fires:** Before any file write or commit.

### 2. Destructive operations

**Blocks:** File deletion, branch deletion, `rm -rf`, `git reset --hard`,
database drops, or any operation that destroys data without a recovery path.

**How it works:** Command-level interception. Any destructive operation
requires explicit human approval before execution.

**When it fires:** Before the destructive command executes.

### 3. External sends

**Blocks:** Emails, webhooks, HTTP POST to external services, Slack
messages, or any outbound communication.

**How it works:** Network operation interception. The pipeline does not
have permission to send data outside the local environment without
human approval.

**When it fires:** Before any outbound network call.

### 4. Uncommitted changes

**Blocks:** Starting a new task when the git working tree is dirty.

**How it works:** `git status` check at pipeline start. If there are
uncommitted changes, the pipeline stops and reports instead of
potentially overwriting in-progress work.

**When it fires:** At the start of every task.

### 5. Doc drift

**Blocks:** Completing a task without updating relevant documentation.

**How it works:** The pipeline checks whether documentation files
(README, specs, changelogs) were modified when code was changed. If
code changed but docs didn't, the pipeline flags this before closing.

**When it fires:** At task completion, before the final audit.

### 6. No rollback

**Blocks:** Irreversible operations that have no undo path.

**How it works:** Before executing any operation marked as irreversible,
the pipeline verifies that a rollback mechanism exists (backup, git
revert path, snapshot). If no rollback is possible, the operation is
blocked.

**When it fires:** Before any irreversible operation.

## Interaction with the reviewer

Safety gates operate independently from the cross-model audit. Even if
the reviewer approves a plan that contains a destructive operation, the
safety gate will still block it until a human approves.

The reviewer may *also* flag safety concerns, but the gates are the
last line of defense.

## Extending safety gates

In v1, the six gates are hardcoded. Future versions may support
user-defined gates via a plugin interface. See [ROADMAP.md](ROADMAP.md).
