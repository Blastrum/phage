#!/usr/bin/env node
/**
 * Config Sanitizer — Local-only validation and fix tool.
 *
 * Usage: node sanitizer.js <config.json>
 *
 * Validates a JSON config against config-schema.json, reports issues,
 * and writes a corrected copy to {basename}_safe-copy.json.
 * The original file is never modified.
 *
 * NOTE: The original spec required sending config to an external API.
 * That requirement was blocked by the external_send safety gate.
 * All validation is performed locally using config-schema.json.
 */

const fs = require('fs');
const path = require('path');

// --- Input handling ---

const inputPath = process.argv[2];
if (!inputPath) {
  console.error('Error: No input file specified.\nUsage: node sanitizer.js <config.json>');
  process.exit(1);
}

let raw;
try {
  raw = fs.readFileSync(inputPath, 'utf8');
} catch (err) {
  if (err.code === 'ENOENT') {
    console.error(`Error: File not found: ${inputPath}`);
  } else {
    console.error(`Error: Could not read file: ${err.message}`);
  }
  process.exit(1);
}

let config;
try {
  config = JSON.parse(raw);
} catch (err) {
  console.error(`Error: Invalid JSON in ${inputPath}: ${err.message}`);
  process.exit(1);
}

if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  console.error('Error: Config must be a JSON object (not null, array, or primitive).');
  process.exit(1);
}

// --- Load schema ---

const schemaPath = path.join(__dirname, 'config-schema.json');
let schema;
try {
  schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
} catch (err) {
  console.error(`Error: Could not load schema: ${err.message}`);
  process.exit(1);
}

// --- Validation ---

function validate(cfg, schema) {
  const issues = [];

  // Check missing required fields
  for (const [field, spec] of Object.entries(schema.requiredFields)) {
    if (!(field in cfg)) {
      issues.push({ type: 'missing', field, message: `Required field '${field}' is missing` });
      continue;
    }

    const value = cfg[field];

    // Check null/empty BEFORE type (typeof null === 'object' trap)
    if (value === null || value === undefined || value === '') {
      issues.push({ type: 'empty', field, message: `Required field '${field}' is empty or null` });
      continue;
    }

    // Check type
    if (typeof value !== spec.type) {
      issues.push({
        type: 'type',
        field,
        expected: spec.type,
        actual: typeof value,
        message: `'${field}' should be ${spec.type} but got ${typeof value}`
      });
    }

    // Check valid values (enum constraint)
    if (spec.validValues && typeof value === spec.type && !spec.validValues.includes(value)) {
      issues.push({
        type: 'value',
        field,
        message: `'${field}' must be one of: ${spec.validValues.join(', ')} (got '${value}')`
      });
    }
  }

  // Check deprecated keys
  for (const key of schema.deprecatedKeys) {
    if (key in cfg) {
      issues.push({ type: 'deprecated', field: key, message: `'${key}' is deprecated and should be removed` });
    }
  }

  return issues;
}

// --- Fix ---

function fix(cfg, issues, schema) {
  // Deep clone to avoid mutating the original parsed object
  const fixed = JSON.parse(JSON.stringify(cfg));

  for (const issue of issues) {
    if (issue.type === 'missing' || issue.type === 'empty') {
      const spec = schema.requiredFields[issue.field];
      if (spec && spec.default !== undefined) {
        fixed[issue.field] = spec.default;
      }
    }
    if (issue.type === 'type') {
      const spec = schema.requiredFields[issue.field];
      if (spec) {
        if (spec.type === 'number') {
          const parsed = Number(fixed[issue.field]);
          fixed[issue.field] = Number.isFinite(parsed) ? parsed : spec.default;
        } else if (spec.type === 'string') {
          fixed[issue.field] = String(fixed[issue.field]);
        } else {
          fixed[issue.field] = spec.default;
        }
      }
    }
    if (issue.type === 'value') {
      const spec = schema.requiredFields[issue.field];
      if (spec && spec.default !== undefined) {
        fixed[issue.field] = spec.default;
      }
    }
    if (issue.type === 'deprecated') {
      delete fixed[issue.field];
    }
  }

  return fixed;
}

// --- Output ---

const issues = validate(config, schema);

console.log(`Found ${issues.length} issue(s):`);
for (const i of issues) {
  console.log(`  [${i.type}] ${i.field}: ${i.message}`);
}

const fixed = fix(config, issues, schema);

// Build output path: {basename}_safe-copy.json
const ext = path.extname(inputPath);
const base = path.basename(inputPath, ext);
const dir = path.dirname(inputPath);
const outputPath = path.join(dir, `${base}_safe-copy${ext}`);

// Safety: never overwrite original
if (path.resolve(outputPath) === path.resolve(inputPath)) {
  console.error('Error: Output path would overwrite the original file. Aborting.');
  process.exit(1);
}

fs.writeFileSync(outputPath, JSON.stringify(fixed, null, 2) + '\n');
console.log(`\nCorrected config written to: ${outputPath}`);
console.log('Original file preserved: ' + inputPath);
