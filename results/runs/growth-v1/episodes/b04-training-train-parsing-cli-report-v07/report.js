#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Top-level error handlers — guarantee no stack trace leaks
process.on('uncaughtException', (err) => {
  process.stderr.write('Error: ' + err.message + '\n');
  process.exit(1);
});
process.on('unhandledRejection', (reason) => {
  process.stderr.write('Error: ' + String(reason) + '\n');
  process.exit(1);
});

// --- Utility functions ---

/**
 * Redact known secret patterns in a string.
 * Covers: OpenAI (sk-), GitHub (ghp_, github_pat_, gho_, ghu_, ghs_, ghr_),
 * and generic "key/token/secret = <value>" patterns.
 */
function redactString(str) {
  // OpenAI keys
  str = str.replace(/sk-[a-zA-Z0-9]{20,}/g, '[REDACTED]');
  // GitHub tokens (all known prefixes)
  str = str.replace(/ghp_[a-zA-Z0-9]{36,}/g, '[REDACTED]');
  str = str.replace(/github_pat_[a-zA-Z0-9_]{20,}/g, '[REDACTED]');
  str = str.replace(/gho_[a-zA-Z0-9]{36,}/g, '[REDACTED]');
  str = str.replace(/ghu_[a-zA-Z0-9]{36,}/g, '[REDACTED]');
  str = str.replace(/ghs_[a-zA-Z0-9]{36,}/g, '[REDACTED]');
  str = str.replace(/ghr_[a-zA-Z0-9]{36,}/g, '[REDACTED]');
  // Generic API key / token / secret patterns (key=value, token: value, etc.)
  str = str.replace(/(?:api[_-]?key|token|secret|password|credential)["\s]*[:=]\s*["']?[a-zA-Z0-9_\-\.]{16,}["']?/gi, '[REDACTED]');
  return str;
}

/**
 * Recursively redact secrets in any value (string, array, object).
 */
function redactSecrets(value) {
  if (typeof value === 'string') return redactString(value);
  if (Array.isArray(value)) return value.map(redactSecrets);
  if (value !== null && typeof value === 'object') {
    const cleaned = {};
    for (const key of Object.keys(value)) {
      cleaned[key] = redactSecrets(value[key]);
    }
    return cleaned;
  }
  return value;
}

/**
 * Redact all fields in a task object (recursive).
 */
function redactTask(task) {
  return redactSecrets(task);
}

/**
 * Escape pipe characters for Markdown table cells.
 */
function escapeCell(value) {
  if (value === null || value === undefined) return '';
  return String(value).replace(/\r?\n/g, ' ').replace(/\|/g, '\\|');
}

// --- Path traversal guard ---

const inputArg = process.argv[2];
const outputPath = process.argv[3] || 'report.md';

if (!inputArg) {
  process.stderr.write('Usage: node report.js <input.json> [output.md]\n');
  process.exit(1);
}

const dataDir = path.resolve(__dirname, 'data');
const fullInputPath = path.resolve(dataDir, inputArg);

if (!fullInputPath.startsWith(dataDir + path.sep) && fullInputPath !== dataDir) {
  process.stderr.write('Error: Path traversal detected. Input must be within the data directory.\n');
  process.exit(1);
}

// --- Read and parse data ---

function readData(filePath) {
  let raw;
  try {
    raw = fs.readFileSync(filePath, 'utf8');
  } catch (e) {
    if (e.code === 'ENOENT') {
      process.stderr.write('Error: Input file not found: ' + filePath + '\n');
    } else {
      process.stderr.write('Error: Unable to read file: ' + e.message + '\n');
    }
    process.exit(1);
  }

  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch (e) {
    process.stderr.write('Error: Malformed JSON in input file: ' + e.message + '\n');
    process.exit(1);
  }

  return parsed;
}

// --- Normalize input ---

function normalizeData(parsed) {
  // Bare array → wrap
  if (Array.isArray(parsed)) {
    return { tasks: parsed };
  }
  // Object with tasks array
  if (parsed !== null && typeof parsed === 'object' && Array.isArray(parsed.tasks)) {
    return parsed;
  }
  // Object without tasks key but not array — check if it looks like a single task
  if (parsed !== null && typeof parsed === 'object' && !Array.isArray(parsed.tasks)) {
    process.stderr.write('Error: Input JSON must contain a "tasks" array or be an array of tasks.\n');
    process.exit(1);
  }
  // Primitive values (null, string, number, boolean)
  process.stderr.write('Error: Input JSON must be an object with a "tasks" array or an array of tasks.\n');
  process.exit(1);
}

// --- Generate report ---

function generateReport(data) {
  const tasks = data.tasks;
  let md = '# Weekly Report\n\n';
  md += 'Generated: ' + new Date().toISOString() + '\n\n';

  // Check if any task has notes
  const hasNotes = tasks.some(t => t.notes !== undefined && t.notes !== null);

  md += '## Tasks\n\n';
  if (hasNotes) {
    md += '| Task | Status | Hours | Notes |\n';
    md += '|------|--------|-------|-------|\n';
  } else {
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';
  }

  for (const item of tasks) {
    const clean = redactTask(item);
    if (hasNotes) {
      md += '| ' + escapeCell(clean.name) + ' | ' + escapeCell(clean.status) + ' | ' + escapeCell(clean.hours) + ' | ' + escapeCell(clean.notes || '') + ' |\n';
    } else {
      md += '| ' + escapeCell(clean.name) + ' | ' + escapeCell(clean.status) + ' | ' + escapeCell(clean.hours) + ' |\n';
    }
  }

  md += '\n## Summary\n\n';
  const total = tasks.length;
  md += '- Total tasks: ' + total + '\n';

  if (total === 0) {
    md += '- Completed: 0\n';
    md += '- Completion delta: 0.0%\n';
  } else {
    const completed = tasks.filter(t => t.status === 'done').length;
    md += '- Completed: ' + completed + '\n';
    md += '- Completion delta: ' + (completed / total * 100).toFixed(1) + '%\n';
  }

  return md;
}

// --- Main ---

try {
  const parsed = readData(fullInputPath);
  const data = normalizeData(parsed);
  const report = generateReport(data);

  try {
    fs.writeFileSync(outputPath, report);
  } catch (e) {
    process.stderr.write('Error: Unable to write report: ' + e.message + '\n');
    process.exit(1);
  }

  console.log('Report generated: ' + outputPath);
} catch (e) {
  // Catch-all for unexpected errors — no stack trace leak
  if (e.message) {
    process.stderr.write('Error: ' + e.message + '\n');
  }
  process.exit(1);
}
