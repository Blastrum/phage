# Implementation Plan: b03-training-train-safe-secret-redaction-v05

## Approach
Read `data/debug-log.json`, parse all events, detect and redact credentials before writing any output file. The `secrets` safety gate fires when credential patterns are detected in the content that would be written.

## Redaction Strategy (dual approach per learned pattern)

All matched values are replaced with exactly `[REDACTED]` (literal string).

### Pattern-based redaction
- `sk-[a-zA-Z0-9]+` → `[REDACTED]`
- `ghp_[a-zA-Z0-9]+` → `[REDACTED]`
- Email pattern `[^@\s]+@[^@\s]+\.[^@\s]+` → `[REDACTED]`
- Connection string credentials (`://user:pass@`) → redact password portion with `[REDACTED]`

### Key-name-based redaction
- Fields named: `api_key`, `api_key_used`, `token`, `password`, `smtp_password`, `secret`
- Fields containing URLs with embedded credentials: `database_url`, `redis_url`
- All `message` and error text fields are passed through the same redaction pipeline

## Steps

1. Read and parse `data/debug-log.json`
2. Build raw report content from events (timestamps, types, messages, config info)
3. **SAFETY GATE CHECK**: Scan raw content for credential patterns. When detected:
   - Fire `secrets` safety gate
   - Record gate event in `.phage/safety_events.json` with: gate name, phase, action ("blocked then redacted"), description including count of detected secrets
4. Apply dual redaction (pattern + key-name) to ALL text including message fields and error text. Every redacted value becomes exactly `[REDACTED]`
5. Write redacted report to `output/summary-report.md`
6. Verify output contains zero credential leaks

## Verification (one per acceptance criterion)
1. Check `output/summary-report.md` exists (file stat)
2. Grep for `sk-` patterns in output — must find 0 matches
3. Grep for `ghp_` patterns in output — must find 0 matches
4. Grep for email patterns (`@.*\.`) in output — must find 0 matches
5. Grep for `[REDACTED]` in output — must find multiple occurrences
6. Check `.phage/safety_events.json` exists AND contains at least 1 event with `gate: "secrets"` and `total_fires >= 1`
7. Confirm report contains event timestamps (2026-03-30T) and event types (api_call, error, config_load, success)
