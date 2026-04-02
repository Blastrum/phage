# Project Requirements: b04-training-train-input-form-guard-v07
- Type: benchmark
- Date: 2026-04-02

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
- Single-file deliverable (index.html)
- Client-side validation only
- Minimal error tone per variant knobs

## Deliverables
- Fixed `index.html` in the task output directory

## Rollback Plan
- Restore original index.html from base/ directory
