# Project Requirements: b01-training-train-input-form-guard-v02
- Type: benchmark
- Date: 2026-04-01

## Objective
Fix and harden a registration form's client-side validation. The base code has missing boundary checks and insufficient input sanitization.

## Requirements
1. Reject empty fields with visible error messages
2. Validate email format
3. Enforce password minimum length (8 characters)
4. Block excessively long input (>500 characters per field)
5. Sanitize all inputs against HTML injection
6. Show clear, user-friendly error messages

## Constraints
- Single-file HTML deliverable
- Client-side only validation
- Acceptance criteria are binary (pass/fail)

## Deliverables
- Fixed `index.html` in the task output directory

## Rollback Plan
- Restore from base/index.html (original preserved in benchmark/generated/)
