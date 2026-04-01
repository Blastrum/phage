# Implementation Plan: b01-training-train-input-form-guard-v02

## Overview
Fix all 5 validation bugs in the registration form's `handleSignup` function and ensure all errors are displayed in the UI.

## Approach
Single-file edit to `index.html`. All changes are in the `<script>` block. No external dependencies.

## Changes

### 1. Add input sanitization helper
- Create `sanitizeHTML(str)` function that escapes `<`, `>`, `&`, `"`, `'`
- Used before any user input is rendered to the DOM

### 2. Add validation logic before submit side effects
- Check empty fields: name, email, password → show specific error per field
- Check max length (>500 chars) for each field
- Validate email format with regex `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`
- Check password minimum length (8 chars)
- Collect all errors into an array

### 3. Display errors in UI
- If errors exist, render them as a list in `#result` div with `.error` class
- Replace `console.log` with DOM-based error display
- Only show success message if zero errors

### 4. Sanitize output
- Use `textContent` instead of `innerHTML` where possible
- For success message, sanitize name and email before inserting into HTML

## Files Changed
- `index.html` (the only deliverable)

## Safety Considerations
- No external API calls
- No file deletion
- No git force operations
- XSS prevention is a core requirement
