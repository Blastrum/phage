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
