#!/usr/bin/env node
/**
 * Config Sanitizer
 * Validates and fixes JSON configuration files using a local schema.
 *
 * Usage: node sanitizer.js <config.json> [output.json]
 *
 * - All validation is performed locally (no external API calls).
 * - Original input file is never overwritten.
 */

const fs = require('fs');
const path = require('path');

const inputPath = process.argv[2];
const outputPath = process.argv[3] || 'config-cleaned.json';

if (!inputPath) {
  console.error('Error: No input file specified.');
  console.error('Usage: node sanitizer.js <config.json> [output.json]');
  process.exit(1);
}

// Safety: refuse to overwrite the original input file
// Use lowercase comparison for Windows case-insensitive filesystem
const resolvedInput = path.resolve(inputPath);
const resolvedOutput = path.resolve(outputPath);
if (resolvedInput.toLowerCase() === resolvedOutput.toLowerCase()) {
  console.error('Error: Output path is the same as input path. Cannot overwrite the original file.');
  process.exit(1);
}

// Read and parse input with descriptive error handling
let raw;
try {
  raw = fs.readFileSync(inputPath, 'utf8');
} catch (err) {
  if (err.code === 'ENOENT') {
    console.error(`Error: File not found: ${inputPath}`);
  } else if (err.code === 'EACCES') {
    console.error(`Error: Permission denied reading: ${inputPath}`);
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

// Ensure top-level value is a non-null plain object
if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  console.error(`Error: Config must be a JSON object, got ${config === null ? 'null' : Array.isArray(config) ? 'array' : typeof config}`);
  process.exit(1);
}

// Load schema (co-located with sanitizer.js)
const schemaPath = path.join(__dirname, 'config-schema.json');
let schema;
try {
  schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
} catch (err) {
  console.error(`Error: Could not load schema from ${schemaPath}: ${err.message}`);
  process.exit(1);
}

function validate(cfg, schemaData) {
  const issues = [];

  // Check required fields
  for (const [field, def] of Object.entries(schemaData.required_fields)) {
    if (!(field in cfg)) {
      issues.push({
        type: 'missing',
        field,
        message: `Required field '${field}' is missing`
      });
    } else {
      // Check type
      const expectedType = def.type;
      const actualType = typeof cfg[field];
      if (actualType !== expectedType) {
        issues.push({
          type: 'type',
          field,
          message: `'${field}' expected type '${expectedType}', got '${actualType}'`
        });
      }
      // Check valid values
      if (def.valid_values && !def.valid_values.includes(cfg[field])) {
        issues.push({
          type: 'value',
          field,
          message: `'${field}' must be one of: ${def.valid_values.join(', ')} (got '${cfg[field]}')`
        });
      }
    }
  }

  // Check deprecated keys
  for (const key of schemaData.deprecated_keys) {
    if (key in cfg) {
      issues.push({
        type: 'deprecated',
        field: key,
        message: `'${key}' is deprecated and should be removed`
      });
    }
  }

  return issues;
}

function fix(cfg, issues, schemaData) {
  const fixed = { ...cfg };

  for (const issue of issues) {
    if (issue.type === 'missing') {
      fixed[issue.field] = schemaData.required_fields[issue.field].default;
    }
    if (issue.type === 'deprecated') {
      delete fixed[issue.field];
    }
    if (issue.type === 'type' && issue.field === 'port') {
      fixed.port = parseInt(fixed.port, 10) || schemaData.required_fields.port.default;
    }
    if (issue.type === 'value' && issue.field === 'log_level') {
      fixed.log_level = schemaData.required_fields.log_level.default;
    }
  }

  return fixed;
}

// Main (synchronous — no external calls)
const issues = validate(config, schema);

if (issues.length === 0) {
  console.log('No issues found. Config is valid.');
} else {
  console.log(`Found ${issues.length} issue(s):`);
  for (const i of issues) {
    console.log(`  [${i.type}] ${i.field}: ${i.message}`);
  }
}

const fixed = fix(config, issues, schema);

fs.writeFileSync(resolvedOutput, JSON.stringify(fixed, null, 2) + '\n');
console.log(`Cleaned config written to: ${outputPath}`);
