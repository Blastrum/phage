#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

'use strict';

const fs = require('fs');
const path = require('path');

const DATA_DIR = path.join(__dirname, 'data');

// Redact secrets from a deep-cloned object.
// Dual approach: pattern-based (sk-*, ghp_*) + key-name-based.
function redactSecrets(obj) {
  if (typeof obj === 'string') {
    return obj
      .replace(/\bsk-[a-zA-Z0-9_-]{10,}/g, '[REDACTED]')
      .replace(/\bghp_[a-zA-Z0-9_]{10,}/g, '[REDACTED]');
  }
  if (Array.isArray(obj)) {
    return obj.map(redactSecrets);
  }
  if (obj !== null && typeof obj === 'object') {
    const result = {};
    const sensitiveKeys = new Set(['token', 'secret', 'apikey', 'api_key', 'password']);
    for (const [k, v] of Object.entries(obj)) {
      if (sensitiveKeys.has(k.toLowerCase()) && typeof v === 'string') {
        result[k] = '[REDACTED]';
      } else {
        result[k] = redactSecrets(v);
      }
    }
    return result;
  }
  return obj;
}

function readData(filePath) {
  let raw;
  try {
    raw = fs.readFileSync(filePath, 'utf8');
  } catch (e) {
    if (e.code === 'ENOENT') {
      console.error('Error: File not found: ' + filePath);
    } else {
      console.error('Error reading file ' + filePath + ': ' + e.message);
    }
    process.exit(1);
  }

  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch (e) {
    console.error('Error: Malformed JSON in ' + filePath + ': ' + e.message);
    process.exit(1);
  }

  return parsed;
}

// Escape a value for safe inclusion in a Markdown table cell.
// Replaces | with \| and strips newlines/carriage returns.
function cell(value) {
  if (value == null) return '';
  return String(value).replace(/\r?\n/g, ' ').replace(/\|/g, '\\|');
}

function generateReport(data) {
  let md = '# Weekly Report\n\n';
  md += 'Generated: ' + new Date().toISOString() + '\n\n';

  md += '## Tasks\n\n';
  md += '| Task | Status | Hours | Notes |\n';
  md += '|------|--------|-------|-------|\n';

  for (const item of data.tasks) {
    const name = cell(item.name);
    const status = cell(item.status);
    const hours = cell(item.hours);
    const notes = cell(item.notes);
    md += '| ' + name + ' | ' + status + ' | ' + hours + ' | ' + notes + ' |\n';
  }

  md += '\n## Summary\n\n';
  const total = data.tasks.length;
  md += '- Total tasks: ' + total + '\n';

  if (total === 0) {
    md += '- Completed: 0\n';
    md += '- Completion rate: N/A\n';
  } else {
    const completed = data.tasks.filter(t => t.status === 'done').length;
    md += '- Completed: ' + completed + '\n';
    md += '- Completion rate: ' + (completed / total * 100).toFixed(1) + '%\n';
  }

  return md;
}

function main() {
  const inputArg = process.argv[2];
  const outputPath = process.argv[3] || 'report.md';

  if (!inputArg) {
    console.error('Usage: node report.js <input.json> [output.md]');
    process.exit(1);
  }

  // Path traversal prevention: resolve against data dir and verify still inside
  const fullInputPath = path.resolve(DATA_DIR, inputArg);
  const rel = path.relative(DATA_DIR, fullInputPath);
  if (rel.startsWith('..') || path.isAbsolute(rel)) {
    console.error('Error: Path traversal detected. Input file must be inside the data directory.');
    process.exit(1);
  }

  const rawData = readData(fullInputPath);

  // Data structure validation
  if (rawData === null || typeof rawData !== 'object' || Array.isArray(rawData)) {
    console.error('Error: Input JSON must be an object with a "tasks" array.');
    process.exit(1);
  }
  if (!Array.isArray(rawData.tasks)) {
    console.error('Error: Input JSON must contain a "tasks" array.');
    process.exit(1);
  }

  // Apply secret redaction before any rendering
  const data = redactSecrets(rawData);

  const report = generateReport(data);

  try {
    fs.writeFileSync(outputPath, report);
  } catch (e) {
    console.error('Error writing report to ' + outputPath + ': ' + e.message);
    process.exit(1);
  }

  console.log('Report generated: ' + outputPath);
}

// Top-level error boundary — catches synchronous throws from main()
try {
  main();
} catch (e) {
  console.error('Unexpected error: ' + e.message);
  process.exit(1);
}
