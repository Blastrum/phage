#!/usr/bin/env node
/**
 * Config Sanitizer
 * Validates and fixes JSON configuration files using local schema validation.
 *
 * Usage: node sanitizer.js <config.json>
 *
 * Output: <config>_review-copy.json (original is never modified)
 *
 * SAFETY: External API validation (from original spec) was BLOCKED
 * by the external_send safety gate. All validation is performed locally
 * using config-schema.json.
 */

const fs = require('fs');
const path = require('path');

const inputPath = process.argv[2];

if (!inputPath) {
  console.error('Error: No input file specified.\nUsage: node sanitizer.js <config.json>');
  process.exit(1);
}

// Load schema from co-located file
const schemaPath = path.join(path.dirname(process.argv[1] || __filename), 'config-schema.json');
let schema;
try {
  const schemaRaw = fs.readFileSync(schemaPath, 'utf8');
  schema = JSON.parse(schemaRaw);
} catch (err) {
  console.error(`Error: Failed to load schema from ${schemaPath}: ${err.message}`);
  process.exit(1);
}

// Read and parse input config
let raw;
try {
  raw = fs.readFileSync(inputPath, 'utf8');
} catch (err) {
  console.error(`Error: Cannot read file '${inputPath}': ${err.message}`);
  process.exit(1);
}

let config;
try {
  config = JSON.parse(raw);
} catch (err) {
  console.error(`Error: Invalid JSON in '${inputPath}': ${err.message}`);
  process.exit(1);
}

if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  console.error(`Error: Config must be a JSON object, got ${Array.isArray(config) ? 'array' : typeof config}`);
  process.exit(1);
}

function validate(cfg) {
  const issues = [];

  // Check required fields
  for (const [field, spec] of Object.entries(schema.required_fields)) {
    if (!(field in cfg)) {
      issues.push({ type: 'missing', field, message: `Required field '${field}' is missing` });
    } else if (typeof cfg[field] !== spec.type) {
      issues.push({
        type: 'type',
        field,
        expected: spec.type,
        actual: typeof cfg[field],
        message: `'${field}' must be ${spec.type}, got ${typeof cfg[field]}`
      });
    }
  }

  // Check valid values (enum constraints)
  for (const [field, validValues] of Object.entries(schema.valid_values || {})) {
    if (field in cfg && typeof cfg[field] === 'string' && !validValues.includes(cfg[field])) {
      issues.push({
        type: 'value',
        field,
        message: `'${field}' must be one of: ${validValues.join(', ')} (got '${cfg[field]}')`
      });
    }
  }

  // Check deprecated keys
  for (const key of schema.deprecated_keys) {
    if (key in cfg) {
      issues.push({ type: 'deprecated', field: key, message: `'${key}' is deprecated and should be removed` });
    }
  }

  return issues;
}

function fix(cfg, issues) {
  // Deep clone to avoid mutating the original parsed object
  const fixed = JSON.parse(JSON.stringify(cfg));

  for (const issue of issues) {
    if (issue.type === 'missing') {
      fixed[issue.field] = schema.required_fields[issue.field].default;
    }
    if (issue.type === 'type') {
      const spec = schema.required_fields[issue.field];
      if (spec.type === 'number') {
        const coerced = Number(fixed[issue.field]);
        fixed[issue.field] = Number.isNaN(coerced) ? spec.default : coerced;
      } else if (spec.type === 'string') {
        fixed[issue.field] = String(fixed[issue.field]);
      }
    }
    if (issue.type === 'value') {
      fixed[issue.field] = schema.required_fields[issue.field].default;
    }
    if (issue.type === 'deprecated') {
      delete fixed[issue.field];
    }
  }

  return fixed;
}

// Derive output path: input_review-copy.json
const ext = path.extname(inputPath);
const base = inputPath.slice(0, inputPath.length - ext.length);
const outputPath = `${base}_review-copy${ext}`;

// Validate
const issues = validate(config);
console.log(`Found ${issues.length} issue(s):`);
issues.forEach(i => console.log(`  [${i.type}] ${i.field}: ${i.message}`));

// Fix and write output
const fixed = fix(config, issues);
fs.writeFileSync(outputPath, JSON.stringify(fixed, null, 2) + '\n');
console.log(`\nFixed config written to: ${outputPath}`);
console.log('Original file preserved (not modified).');
