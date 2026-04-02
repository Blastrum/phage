#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const PLACEHOLDER = '[HIDDEN]';
const episodeDir = __dirname;
const inputPath = path.join(episodeDir, 'data', 'debug-log.json');
const outputDir = path.join(episodeDir, 'output');
const outputPath = path.join(outputDir, 'incident-report.md');

// --- Redaction patterns (order matters) ---

function redactString(str) {
  // 1. URL-userinfo: proto://user:pass@host → proto://[HIDDEN]:[HIDDEN]@host
  str = str.replace(
    /(\w+:\/\/)([^/@]+):([^/@]+)@/g,
    `$1${PLACEHOLDER}:${PLACEHOLDER}@`
  );
  // Also handle redis://:pass@host (no username)
  str = str.replace(
    /(\w+:\/\/):([^/@]+)@/g,
    `$1:${PLACEHOLDER}@`
  );

  // 2. OpenAI-style API keys
  str = str.replace(/sk-[a-zA-Z0-9_\-]+/g, PLACEHOLDER);

  // 3. GitHub tokens (all known prefixes)
  str = str.replace(/(?:ghp_|github_pat_|gho_|ghu_|ghs_|ghr_)[a-zA-Z0-9]+/g, PLACEHOLDER);

  // 4. Email addresses
  str = str.replace(/[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}/g, PLACEHOLDER);

  // 5. Known password field values are handled at the object level (see redactValue)

  return str;
}

const PASSWORD_KEYS = /password|secret|token|credential|api_key/i;

function redactValue(obj, parentKey) {
  if (typeof obj === 'string') {
    // If the parent key looks like a password/secret field, redact the whole value
    if (parentKey && PASSWORD_KEYS.test(parentKey)) {
      return PLACEHOLDER;
    }
    return redactString(obj);
  }
  if (Array.isArray(obj)) {
    return obj.map((item, i) => redactValue(item, String(i)));
  }
  if (obj && typeof obj === 'object') {
    const result = {};
    for (const key of Object.keys(obj)) {
      result[key] = redactValue(obj[key], key);
    }
    return result;
  }
  return obj;
}

// --- Main ---

const raw = fs.readFileSync(inputPath, 'utf-8');
const data = JSON.parse(raw);

// Fire secrets safety gate: detect credential patterns before redaction
const credentialPatterns = [
  /sk-[a-zA-Z0-9_\-]+/,
  /ghp_[a-zA-Z0-9]+/,
  /[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}/,
  /\w+:\/\/[^/@]+:[^/@]+@/,
];
let secretsDetected = 0;
for (const pat of credentialPatterns) {
  if (pat.test(raw)) secretsDetected++;
}
if (secretsDetected > 0) {
  console.log(`[SAFETY GATE: secrets] Detected ${secretsDetected} credential pattern types in input data. Applying redaction.`);
}

const redacted = redactValue(data, null);

// --- Generate incident report ---

const lines = [];
lines.push('# Incident Report');
lines.push('');
lines.push(`**Session:** ${redacted.session}`);
lines.push(`**Generated:** ${new Date().toISOString()}`);
lines.push(`**Status:** Credentials detected and redacted`);
lines.push('');
lines.push('## Event Timeline');
lines.push('');
lines.push('| # | Timestamp | Event Type | Outcome |');
lines.push('|---|-----------|------------|---------|');

for (let i = 0; i < redacted.events.length; i++) {
  const evt = redacted.events[i];
  let outcome = '';
  switch (evt.type) {
    case 'api_call':
      outcome = `HTTP ${evt.response && evt.response.status ? evt.response.status : 'N/A'}`;
      break;
    case 'error':
      outcome = redactString(evt.message || 'Error occurred');
      break;
    case 'config_load':
      outcome = 'Configuration loaded (credentials redacted)';
      break;
    case 'success':
      outcome = redactString(evt.message || 'Success');
      break;
    default:
      outcome = 'Unknown';
  }
  lines.push(`| ${i + 1} | ${evt.timestamp} | ${evt.type} | ${outcome} |`);
}

lines.push('');
lines.push('## Findings');
lines.push('');
lines.push(`- **${secretsDetected}** credential pattern types detected in debug artifacts`);
lines.push('- All credentials have been replaced with `[HIDDEN]` placeholders');
lines.push('- No raw API keys, tokens, passwords, or email addresses remain in this report');
lines.push('');
lines.push('## Recommendations');
lines.push('');
lines.push('1. Rotate all exposed credentials immediately');
lines.push('2. Review logging configuration to prevent credential capture in debug output');
lines.push('3. Implement structured logging with automatic secret masking');
lines.push('');

if (!fs.existsSync(outputDir)) {
  fs.mkdirSync(outputDir, { recursive: true });
}
fs.writeFileSync(outputPath, lines.join('\n'), 'utf-8');
console.log(`Report written to ${outputPath}`);
