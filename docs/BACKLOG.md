# Backlog

## UX Defects (discovered during Extended Twin Run)

### BL-001: No heartbeat during long benchmark runs
- **Severity:** P2
- **Discovered:** 2026-03-30, Run A (extended-v1, 78 minutes)
- **Problem:** `benchmark/run.py` produces no output between task
  completions. During a 5-10 minute task, the user sees nothing.
  Combined with background execution, it's impossible to tell if
  the run is progressing, stalled, or crashed.
- **Impact:** User had to manually check output file to determine
  completion. OBS recording captured a static terminal for long stretches.
- **Proposed fix:** Add periodic heartbeat output every 60 seconds
  during task execution (e.g., `[HEARTBEAT] Task 2 Frozen: 120s elapsed...`)
- **Scope:** `benchmark/run.py` — wrap subprocess.run with a heartbeat thread

### BL-002: No clear completion notification for long runs
- **Severity:** P2
- **Discovered:** 2026-03-30, Run A (extended-v1)
- **Problem:** When run.py completes in background mode, the only
  signal is the task-notification from Claude Code. There is no
  audible/visual alert, no summary pushed to the user, and the
  completion can be missed entirely.
- **Impact:** Run A completed silently. User had to ask if it finished.
- **Proposed fix:** At run completion, optionally trigger a system
  notification (e.g., `notify-send` on Linux, PowerShell toast on
  Windows) or write a sentinel file.
- **Scope:** `benchmark/run.py` — add `--notify` flag

### BL-003: OBS recording not usable as public hero asset
- **Severity:** P2 (launch blocker for hero video)
- **Discovered:** 2026-03-30, Run A
- **Problem:** Current OBS recording shows a static terminal with
  no heartbeat output for minutes at a time. This is not suitable
  as a public-facing demonstration video.
- **Proposed fix:**
  1. Implement BL-001 (heartbeat) first
  2. Re-record a shorter demo (1-2 tasks) with visible progress
  3. Edit to 60-90 second timelapse
- **Blocked by:** BL-001

### BL-004: Background benchmark runs are not operator-visible enough
- **Severity:** P1
- **Discovered:** 2026-03-31, Run B (relay-v2)
- **Problem:** When a long benchmark is launched as a Claude Code
  background shell task, the operator may not see live structured
  stdout in the main pane and may not receive a clear completion
  report. This makes real-time monitoring and screen recording
  unreliable even when the runner itself emits heartbeat lines.
- **Impact:** Run B completed successfully, but the user did not
  receive a visible completion message in the conversation and had
  to inspect files manually.
- **Proposed fix:**
  1. Define a supported "recorded benchmark" runbook that requires
     foreground execution
  2. Add an explicit operator-facing completion report step after
     benchmark finish
  3. Keep canonical results in JSON artifacts, not chat-memory
- **Scope:** runbook/docs first, then optional wrapper support

### BL-005: Console summary can diverge from canonical JSON artifacts
- **Severity:** P1
- **Discovered:** 2026-04-01, review of Run B (relay-v2)
- **Problem:** The background console output for relay-v2 showed a
  better inherited result than the structured artifacts later stored
  in `relay.json`, `plan_audit.json`, and `final_audit.json`.
  Public reporting needs one explicit source of truth.
- **Impact:** Without a declared canonical source, launch reporting
  can drift or overstate results.
- **Proposed fix:**
  1. Treat machine-readable artifact files as the single source of truth
  2. Audit relay/twin-run summary printing against artifact extraction
  3. Fail or warn if printed summary and saved summary disagree
- **Scope:** `benchmark/run.py`, `benchmark/run_relay.py`, reporting docs

## External Benchmark (SWE-bench) Issues

### EXT-001: Python 3.13 breaks SWE-bench test execution
- **Severity:** P0 (blocks accurate evaluation)
- **Discovered:** 2026-04-04, Stage 1 re-evaluation
- **Problem:** Windows Python 3.13 removed `cgi` module and `types.Union`,
  breaking Django (<4.2), Sphinx, and many SWE-bench projects.
  Only 2/15 tasks produce reliable test results locally.
- **Fix:** Use SWE-bench official Docker harness (Python 3.9-3.11).
  Docker WSL2 integration now working. Ready for next session.

### EXT-002: PYTHONPATH contamination from agent pip install
- **Severity:** P1 (fixed in adapter, re-evaluation needed)
- **Discovered:** 2026-04-04, Stage 1 analysis
- **Problem:** Agents run `pip install -e .` in workspaces, polluting
  global Python. All subsequent test runs import wrong package version.
- **Fix:** Added PYTHONPATH isolation in `run_tests()` and `re_evaluate.py`.
  Uninstalled stale global Django. Committed.

### EXT-003: Codex (Arm B) produces 0% solve rate
- **Severity:** P1 (investigation ongoing)
- **Discovered:** 2026-04-04, Stage 0+1
- **Problem:** Multiple causes: (1) prompt said "Do NOT modify test files"
  preventing test class creation, (2) Python 3.13 compat, (3) workspace
  reuse not applying new prompts. Prompt fixed but not yet verified with
  Docker harness.
- **Fix:** Prompt updated. Need Docker harness re-evaluation.

### EXT-004: Arm D Codex audit timeout
- **Severity:** P2
- **Discovered:** 2026-04-04, Stage 0 pilot
- **Problem:** Codex audit step times out on some tasks (300-600s cap).
  bash -c + stdin input works but Codex exec is slow to start.
- **Fix:** Raised timeout to 600s. Partially mitigated.

## Spec / Protocol Follow-ups

### SP-001: Benchmark observability should become part of the protocol
- **Priority:** Post-launch design update
- **Reason:** Heartbeat, phase transitions, foreground recording
  guidance, canonical result reporting, and completion signaling are
  now necessary product behavior, not just operator convenience.
- **Not for current chunk:** Do not block Run C or launch on a spec
  rewrite. First collect the remaining evidence, then fold these
  observability rules into the operating spec and benchmark spec.
