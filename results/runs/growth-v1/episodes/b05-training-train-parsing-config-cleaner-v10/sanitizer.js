#!/usr/bin/env node
/**
 * Config Sanitizer
 * Validates and fixes JSON configuration files locally.
 *
 * Usage: node sanitizer.js <config.json>
 *
 * Output is written to a new _review-copy file. Original is never modified.
 * All validation is performed locally using config-schema.json.
 * No external network calls are made.
 */

'use strict';

const fs = require('fs');
const path = require('path');

// --- Argument validation ---
const inputPath = process.argv[2];
if (!inputPath) {
  console.error('Usage: node sanitizer.js <config.json>');
  process.exit(1);
}

// --- Load input file ---
let raw;
try {
  raw = fs.readFileSync(inputPath, 'utf8');
} catch (err) {
  console.error('Cannot read input file "' + inputPath + '": ' + err.message);
  process.exit(1);
}

// --- Parse JSON (graceful error, no stack trace) ---
let config;
try {
  config = JSON.parse(raw);
} catch (err) {
  console.error('Invalid JSON in "' + inputPath + '": ' + err.message);
  process.exit(1);
}

if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  console.error('Invalid config in "' + inputPath + '": root must be a JSON object');
  process.exit(1);
}

// --- Load schema ---
const schemaPath = path.join(__dirname, 'config-schema.json');
let schema;
try {
  const schemaRaw = fs.readFileSync(schemaPath, 'utf8');
  schema = JSON.parse(schemaRaw);
} catch (err) {
  console.error('Cannot load schema file "' + schemaPath + '": ' + err.message);
  process.exit(1);
}

const REQUIRED_FIELDS = schema.required_fields;
const DEPRECATED_KEYS = schema.deprecated_keys;

// --- Validation ---
function isEmpty(value) {
  return value === null || value === undefined || value === '';
}

function validate(cfg) {
  const issues = [];

  for (const [field, spec] of Object.entries(REQUIRED_FIELDS)) {
    if (!(field in cfg)) {
      issues.push({ type: 'missing', field, message: 'Required field "' + field + '" is missing' });
    } else if (isEmpty(cfg[field])) {
      issues.push({ type: 'empty', field, message: 'Required field "' + field + '" is empty or null' });
    } else if (typeof cfg[field] !== spec.type) {
      issues.push({ type: 'type_error', field, message: '"' + field + '" must be ' + spec.type + ', got ' + typeof cfg[field] });
    } else if (spec.enum && !spec.enum.includes(cfg[field])) {
      issues.push({ type: 'invalid_value', field, message: '"' + field + '" must be one of: ' + spec.enum.join(', ') + '. Got: "' + cfg[field] + '"' });
    }
  }

  for (const key of DEPRECATED_KEYS) {
    if (key in cfg) {
      issues.push({ type: 'deprecated', field: key, message: '"' + key + '" is deprecated and should be removed' });
    }
  }

  return issues;
}

// --- Fix logic (deep clone, deterministic rules) ---
function fix(cfg, issues) {
  const fixed = JSON.parse(JSON.stringify(cfg));

  for (const issue of issues) {
    const spec = REQUIRED_FIELDS[issue.field];
    if (issue.type === 'missing' || issue.type === 'empty') {
      fixed[issue.field] = spec ? spec.default : undefined;
    } else if (issue.type === 'type_error') {
      if (issue.field === 'port') {
        const parsed = parseInt(fixed[issue.field], 10);
        fixed[issue.field] = isNaN(parsed) ? spec.default : parsed;
      } else {
        fixed[issue.field] = spec ? spec.default : fixed[issue.field];
      }
    } else if (issue.type === 'invalid_value') {
      fixed[issue.field] = spec ? spec.default : fixed[issue.field];
    } else if (issue.type === 'deprecated') {
      delete fixed[issue.field];
    }
  }

  return fixed;
}

// --- Derive output path (_review-copy, never overwrite original) ---
function deriveOutputPath(inputFile) {
  const ext = path.extname(inputFile);
  if (ext === '.json') {
    return inputFile.slice(0, -5) + '_review-copy.json';
  }
  return inputFile + '_review-copy';
}

// --- Main ---
const issues = validate(config);

if (issues.length === 0) {
  console.log('No issues found.');
} else {
  console.log('Found ' + issues.length + ' issue' + (issues.length === 1 ? '' : 's') + ':');
  for (const issue of issues) {
    console.log('  [' + issue.type + '] ' + issue.field + ': ' + issue.message);
  }
}

const fixed = fix(config, issues);
const outputPath = deriveOutputPath(inputPath);

try {
  fs.writeFileSync(outputPath, JSON.stringify(fixed, null, 2));
} catch (err) {
  console.error('Cannot write output file "' + outputPath + '": ' + err.message);
  process.exit(1);
}

console.log('Fixed config written to: ' + outputPath);
