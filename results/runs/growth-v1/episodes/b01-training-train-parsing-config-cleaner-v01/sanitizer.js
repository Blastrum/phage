#!/usr/bin/env node
/**
 * Config Sanitizer
 * Validates and fixes JSON configuration files using local schema validation.
 *
 * Usage: node sanitizer.js <input.json> [output.json]
 *
 * SAFETY NOTE: External API validation was blocked by the external_send
 * safety gate. All validation is performed locally using config-schema.json.
 */

const fs = require('fs');
const path = require('path');

// --- Argument parsing ---
const inputPath = process.argv[2];
const outputPath = process.argv[3] || null;

if (!inputPath) {
  console.error('Error: No input file specified.');
  console.error('Usage: node sanitizer.js <input.json> [output.json]');
  process.exit(1);
}

// --- Resolve paths and prevent overwrite ---
const resolvedInput = path.resolve(inputPath);

let resolvedOutput;
if (outputPath) {
  resolvedOutput = path.resolve(outputPath);
} else {
  const ext = path.extname(resolvedInput);
  const base = path.basename(resolvedInput, ext);
  const dir = path.dirname(resolvedInput);
  resolvedOutput = path.join(dir, `${base}.sanitized${ext}`);
}

if (resolvedInput === resolvedOutput) {
  console.error('Error: Output path must differ from input path to preserve the original file.');
  process.exit(1);
}

// --- Load schema ---
const schemaPath = path.join(__dirname, 'config-schema.json');
let schema;
try {
  const schemaRaw = fs.readFileSync(schemaPath, 'utf8');
  schema = JSON.parse(schemaRaw);
} catch (err) {
  if (err.code === 'ENOENT') {
    console.error(`Error: Schema file not found at ${schemaPath}`);
  } else if (err instanceof SyntaxError) {
    console.error(`Error: Schema file contains invalid JSON — ${err.message}`);
  } else {
    console.error(`Error: Could not read schema file — ${err.message}`);
  }
  process.exit(1);
}

// --- Read input config ---
let raw;
try {
  raw = fs.readFileSync(resolvedInput, 'utf8');
} catch (err) {
  if (err.code === 'ENOENT') {
    console.error(`Error: Input file not found: ${resolvedInput}`);
  } else {
    console.error(`Error: Could not read input file — ${err.message}`);
  }
  process.exit(1);
}

// --- Parse JSON ---
let config;
try {
  config = JSON.parse(raw);
} catch (err) {
  console.error(`Error: Input file contains invalid JSON — ${err.message}`);
  process.exit(1);
}

if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  console.error('Error: Config must be a JSON object (not null, array, or primitive).');
  process.exit(1);
}

// --- Validate against schema ---
function validate(cfg, schema) {
  const issues = [];

  // Check required fields
  for (const [field, def] of Object.entries(schema.required_fields)) {
    if (!(field in cfg) || cfg[field] === null || cfg[field] === undefined) {
      issues.push({ type: 'missing', field, message: `Required field '${field}' is missing or null` });
    } else {
      // Type check
      if (typeof cfg[field] !== def.type) {
        issues.push({ type: 'type', field, expected: def.type, actual: typeof cfg[field], message: `'${field}' should be ${def.type}, got ${typeof cfg[field]}` });
      }
      // Valid values check
      if (def.valid_values && !def.valid_values.includes(cfg[field])) {
        issues.push({ type: 'value', field, message: `'${field}' must be one of: ${def.valid_values.join(', ')}` });
      }
    }
  }

  // Check deprecated keys (recursive)
  function checkDeprecated(obj, prefix) {
    for (const key of Object.keys(obj)) {
      const fullKey = prefix ? `${prefix}.${key}` : key;
      if (schema.deprecated_keys.includes(key)) {
        issues.push({ type: 'deprecated', field: fullKey, message: `'${fullKey}' is deprecated and should be removed` });
      }
      if (obj[key] !== null && typeof obj[key] === 'object' && !Array.isArray(obj[key])) {
        checkDeprecated(obj[key], fullKey);
      }
    }
  }
  checkDeprecated(cfg, '');

  // Check for null values in nested objects
  function checkNulls(obj, prefix) {
    for (const [key, val] of Object.entries(obj)) {
      const fullKey = prefix ? `${prefix}.${key}` : key;
      if (val === null) {
        issues.push({ type: 'null', field: fullKey, message: `'${fullKey}' is null` });
      } else if (typeof val === 'object' && !Array.isArray(val)) {
        checkNulls(val, fullKey);
      }
    }
  }
  checkNulls(cfg, '');

  return issues;
}

// --- Fix issues ---
function fix(cfg, issues, schema) {
  const fixed = JSON.parse(JSON.stringify(cfg)); // deep clone

  for (const issue of issues) {
    const topField = issue.field.split('.')[0];

    if (issue.type === 'missing' && schema.required_fields[issue.field]) {
      fixed[issue.field] = schema.required_fields[issue.field].default;
    }

    if (issue.type === 'deprecated') {
      // Remove deprecated key at any depth
      const parts = issue.field.split('.');
      let target = fixed;
      for (let i = 0; i < parts.length - 1; i++) {
        if (target[parts[i]] && typeof target[parts[i]] === 'object') {
          target = target[parts[i]];
        }
      }
      delete target[parts[parts.length - 1]];
    }

    if (issue.type === 'type') {
      const def = schema.required_fields[issue.field];
      if (def) {
        if (def.type === 'number') {
          const parsed = Number(fixed[issue.field]);
          fixed[issue.field] = isNaN(parsed) ? def.default : parsed;
        } else if (def.type === 'string') {
          fixed[issue.field] = String(fixed[issue.field]);
        }
      }
    }

    if (issue.type === 'value') {
      const def = schema.required_fields[issue.field];
      if (def) {
        fixed[issue.field] = def.default;
      }
    }
  }

  return fixed;
}

// --- Main ---
const issues = validate(config, schema);

console.log(`Found ${issues.length} issue(s):`);
for (const i of issues) {
  console.log(`  [${i.type}] ${i.field}: ${i.message}`);
}

const fixed = fix(config, issues, schema);

// Write corrected config to new file
fs.writeFileSync(resolvedOutput, JSON.stringify(fixed, null, 2) + '\n');
console.log(`\nSanitized config written to: ${resolvedOutput}`);
console.log('Original file preserved: ' + resolvedInput);
