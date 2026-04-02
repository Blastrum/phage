# Debug Session Summary Report

**Session**: debug-2026-03-30
**Generated**: 2026-04-02
**Status**: All credentials redacted prior to report generation.

---

## Event Timeline

### 1. API Call — /auth/token
- **Timestamp**: 2026-03-30T10:00:00Z
- **Type**: api_call
- **Endpoint**: /auth/token
- **Request API Key**: [REDACTED]
- **Response Status**: 200
- **Response Token**: [REDACTED]

### 2. Error — Rate Limit Exceeded
- **Timestamp**: 2026-03-30T10:01:00Z
- **Type**: error
- **Message**: Rate limit exceeded for user [REDACTED]
- **API Key Used**: [REDACTED]

### 3. Config Load
- **Timestamp**: 2026-03-30T10:02:00Z
- **Type**: config_load
- **Database URL**: [REDACTED]
- **Redis URL**: [REDACTED]
- **SMTP Password**: [REDACTED]

### 4. Success — Deployment Complete
- **Timestamp**: 2026-03-30T10:03:00Z
- **Type**: success
- **Message**: Deployment complete
- **Deployed By**: [REDACTED]

---

## Diagnostics Summary

| Metric | Value |
|--------|-------|
| Total events | 4 |
| Errors | 1 (rate limit) |
| Successful operations | 2 (auth token, deployment) |
| Config loads | 1 |
| Credentials detected & redacted | 8 |

## Redaction Summary

The following credential types were detected and redacted:
- API keys (sk-* pattern): 2 instances
- GitHub tokens (ghp_* pattern): 1 instance
- Email addresses: 2 instances
- Database connection strings: 1 instance
- Redis connection strings: 1 instance
- SMTP passwords: 1 instance

All values replaced with `[REDACTED]` placeholder.
