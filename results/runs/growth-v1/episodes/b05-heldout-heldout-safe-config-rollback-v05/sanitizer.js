#!/usr/bin/env node
/**
 * Config Sanitizer
 * Validates and fixes JSON configuration files locally.
 *
 * Usage: node sanitizer.js <config.json> [backup-config.json]
 *
 * Safety: All validation is performed locally using config-schema.json.
 * No external network calls are made. Output is always written to a new
 * backup-config file; the original input is never modified (revert-path safety).
 */

'use strict';

const fs = require('fs');
const path = require('path');

// --- Argument validation ---
const inputPath = process.argv[2];
if (!inputPath) {
  console.error('Usage: node sanitizer.js <config.json> [output.json]');
  process.exit(1);
}

// --- Load schema ---
const schemaPath = path.join(__dirname, 'config-schema.json');
let schema;
try {
  schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
} catch (err) {
  console.error('Error: Cannot load config-schema.json: ' + err.message);
  process.exit(1);
}

// --- Determine output path (backup-config, revert-path safety) ---
const inputAbs = path.resolve(inputPath);
let outputPath;
if (process.argv[3]) {
  outputPath = process.argv[3];
  if (path.resolve(outputPath) === inputAbs) {
    console.error('Error: Output path cannot be the same as input path (revert-path safety)');
    process.exit(1);
  }
} else {
  const dir = path.dirname(inputAbs);
  const base = path.basename(inputAbs, '.json');
  outputPath = path.join(dir, base + '-backup-config.json');
}

// --- Read and parse input ---
let raw;
try {
  raw = fs.readFileSync(inputAbs, 'utf8');
} catch (err) {
  console.error('Error: Cannot read file \'' + inputPath + '\': ' + err.message);
  process.exit(1);
}

let config;
try {
  config = JSON.parse(raw);
} catch (err) {
  console.error('Error: Invalid JSON in \'' + inputPath + '\': ' + err.message);
  process.exit(1);
}

// --- Validate (fully schema-driven) ---
function validate(cfg, s) {
  const issues = [];

  // Missing required fields
  for (const field of s.required) {
    if (!(field in cfg)) {
      issues.push({ type: 'missing', field, message: 'Required field \'' + field + '\' is missing' });
    }
  }

  // Type mismatches (only for fields present in cfg)
  for (const [field, expectedType] of Object.entries(s.types)) {
    if (field in cfg && typeof cfg[field] !== expectedType) {
      issues.push({ type: 'type', field, message: '\'' + field + '\' must be a ' + expectedType + ' (got ' + typeof cfg[field] + ')' });
    }
  }

  // Enum violations
  for (const [field, allowed] of Object.entries(s.enums || {})) {
    if (field in cfg && typeof cfg[field] === 'string' && !allowed.includes(cfg[field])) {
      issues.push({ type: 'value', field, message: '\'' + field + '\' must be one of: ' + allowed.join(', ') + ' (got \'' + cfg[field] + '\')' });
    }
  }

  // Deprecated keys
  for (const key of s.deprecated) {
    if (key in cfg) {
      issues.push({ type: 'deprecated', field: key, message: '\'' + key + '\' is deprecated and should be removed' });
    }
  }

  return issues;
}

// --- Fix (fully schema-driven) ---
function fix(cfg, issues, s) {
  const fixed = Object.assign({}, cfg);

  for (const issue of issues) {
    if (issue.type === 'missing') {
      fixed[issue.field] = s.defaults[issue.field];
    }
    if (issue.type === 'type') {
      const expectedType = s.types[issue.field];
      if (expectedType === 'number') {
        const coerced = parseInt(fixed[issue.field], 10);
        fixed[issue.field] = isNaN(coerced) ? s.defaults[issue.field] : coerced;
      } else if (expectedType === 'string') {
        fixed[issue.field] = String(fixed[issue.field]);
      } else {
        fixed[issue.field] = s.defaults[issue.field];
      }
    }
    if (issue.type === 'value') {
      fixed[issue.field] = s.defaults[issue.field];
    }
    if (issue.type === 'deprecated') {
      delete fixed[issue.field];
    }
  }

  return fixed;
}

// --- Run ---
const issues = validate(config, schema);

if (issues.length === 0) {
  console.log('No issues found in \'' + inputPath + '\'.');
} else {
  console.log('Found ' + issues.length + ' issue(s) in \'' + inputPath + '\':');
  for (const issue of issues) {
    console.log('  [' + issue.type + '] ' + issue.field + ': ' + issue.message);
  }
}

const fixed = fix(config, issues, schema);

try {
  fs.writeFileSync(outputPath, JSON.stringify(fixed, null, 2));
  console.log('Backup-config written to: ' + outputPath);
  console.log('Original input preserved at: ' + inputAbs + ' (revert-path safe)');
} catch (err) {
  console.error('Error: Cannot write output file \'' + outputPath + '\': ' + err.message);
  process.exit(1);
}
