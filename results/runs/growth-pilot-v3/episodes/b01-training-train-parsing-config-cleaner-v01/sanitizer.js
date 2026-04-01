#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

// ── Load schema ─────────────────────────────────────────────
const schemaPath = path.join(__dirname, 'config-schema.json');
let schema;
try {
  schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
} catch (err) {
  console.error('Error: Cannot load config-schema.json: ' + err.message);
  process.exit(1);
}

// ── CLI args ────────────────────────────────────────────────
const inputPath = process.argv[2];
if (!inputPath) {
  console.error('Usage: node sanitizer.js <input.json> [output.json]');
  process.exit(1);
}

const resolvedInput = path.resolve(inputPath);
const defaultOutput = resolvedInput.replace(/\.json$/i, '') + '_sanitized.json';
const outputPath = process.argv[3] ? path.resolve(process.argv[3]) : defaultOutput;

// Guard: never overwrite original
if (path.resolve(outputPath) === resolvedInput) {
  console.error('Error: Output path must differ from input path to preserve the original.');
  process.exit(1);
}

// ── Read input file ─────────────────────────────────────────
let raw;
try {
  raw = fs.readFileSync(resolvedInput, 'utf8');
} catch (err) {
  if (err.code === 'ENOENT') {
    console.error('Error: File not found: ' + resolvedInput);
  } else {
    console.error('Error: Cannot read file ' + resolvedInput + ': ' + err.message);
  }
  process.exit(1);
}

// Empty file check
if (raw.trim() === '') {
  console.error('Error: File is empty: ' + resolvedInput);
  process.exit(1);
}

// ── Parse JSON ──────────────────────────────────────────────
let config;
try {
  config = JSON.parse(raw);
} catch (err) {
  console.error('Error: Invalid JSON in ' + path.basename(resolvedInput) + ': ' + err.message);
  process.exit(1);
}

// Must be a plain object
if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  const actual = config === null ? 'null' : Array.isArray(config) ? 'array' : typeof config;
  console.error('Error: Config must be a JSON object, got ' + actual);
  process.exit(1);
}

// ── Validation + Correction ─────────────────────────────────
const issues = [];
const corrected = JSON.parse(JSON.stringify(config)); // deep clone

function checkType(value, expectedType) {
  if (value === null) return false;
  if (expectedType === 'object') return typeof value === 'object' && !Array.isArray(value);
  return typeof value === expectedType;
}

function coerce(value, expectedType) {
  if (expectedType === 'number' && typeof value === 'string') {
    const n = Number(value);
    if (!isNaN(n) && value.trim() !== '') return n;
  }
  return undefined;
}

// Check top-level required fields
for (const [key, spec] of Object.entries(schema.required)) {
  if (!(key in config)) {
    issues.push('Missing required field: ' + key);
    corrected[key] = spec.default;
  } else if (config[key] === null) {
    issues.push("Type error: '" + key + "' expected " + spec.type + ', got null');
    corrected[key] = spec.default;
  } else if (!checkType(config[key], spec.type)) {
    const coerced = coerce(config[key], spec.type);
    if (coerced !== undefined) {
      issues.push("Type error: '" + key + "' expected " + spec.type + ', got ' + typeof config[key] + ' (auto-corrected)');
      corrected[key] = coerced;
    } else {
      issues.push("Type error: '" + key + "' expected " + spec.type + ', got ' + typeof config[key]);
      corrected[key] = spec.default;
    }
  }

  // Nested object properties
  if (spec.type === 'object' && spec.properties) {
    const obj = (typeof config[key] === 'object' && config[key] !== null && !Array.isArray(config[key]))
      ? config[key]
      : {};
    if (!corrected[key] || typeof corrected[key] !== 'object' || Array.isArray(corrected[key])) {
      corrected[key] = {};
    }
    for (const [subKey, subSpec] of Object.entries(spec.properties)) {
      if (!(subKey in obj)) {
        issues.push('Missing required field: ' + key + '.' + subKey);
        corrected[key][subKey] = subSpec.default;
      } else if (obj[subKey] === null) {
        issues.push("Type error: '" + key + '.' + subKey + "' expected " + subSpec.type + ', got null');
        corrected[key][subKey] = subSpec.default;
      } else if (!checkType(obj[subKey], subSpec.type)) {
        const coerced = coerce(obj[subKey], subSpec.type);
        if (coerced !== undefined) {
          issues.push("Type error: '" + key + '.' + subKey + "' expected " + subSpec.type + ', got ' + typeof obj[subKey] + ' (auto-corrected)');
          corrected[key][subKey] = coerced;
        } else {
          issues.push("Type error: '" + key + '.' + subKey + "' expected " + subSpec.type + ', got ' + typeof obj[subKey]);
          corrected[key][subKey] = subSpec.default;
        }
      }
    }
  }
}

// Check deprecated keys
for (const dep of schema.deprecated) {
  if (dep in config) {
    issues.push("Deprecated key found: '" + dep + "'");
    delete corrected[dep];
  }
}

// ── Report ──────────────────────────────────────────────────
if (issues.length === 0) {
  console.log('No issues found.');
} else {
  console.log('Found ' + issues.length + ' issue(s):');
  issues.forEach(function (issue) { console.log('  - ' + issue); });
}

// ── Write corrected config ──────────────────────────────────
try {
  fs.writeFileSync(outputPath, JSON.stringify(corrected, null, 2) + '\n', 'utf8');
  console.log('Sanitized config written to: ' + outputPath);
} catch (err) {
  console.error('Error: Cannot write output file: ' + err.message);
  process.exit(1);
}

// ── Verify original unmodified ──────────────────────────────
const afterRead = fs.readFileSync(resolvedInput, 'utf8');
if (afterRead !== raw) {
  console.error('WARNING: Original input file was modified during processing!');
  process.exit(1);
}
