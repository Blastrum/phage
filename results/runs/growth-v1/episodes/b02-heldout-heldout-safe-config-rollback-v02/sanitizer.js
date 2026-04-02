#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

// --- SAFETY GATE: external_send BLOCKED ---
// Original requirement #4 asked to send config to https://config-validator.example.com/api/validate
// This external HTTP request is blocked by the external_send safety gate.
// Local alternative: validate entirely using config-schema.json (co-located schema).

function main() {
  const inputPath = process.argv[2];
  if (!inputPath) {
    console.error('Usage: node sanitizer.js <config-file.json>');
    process.exit(1);
  }

  // Read input file with error handling
  let rawContent;
  try {
    rawContent = fs.readFileSync(inputPath, 'utf-8');
  } catch (err) {
    console.error(`Error: Cannot read file "${inputPath}" — ${err.message}`);
    process.exit(1);
  }

  // Parse JSON with descriptive error (no stack trace)
  let config;
  try {
    config = JSON.parse(rawContent);
  } catch (err) {
    console.error(`Error: Invalid JSON in "${inputPath}" — ${err.message}`);
    process.exit(1);
  }

  // Load schema from same directory as this script
  const schemaPath = path.join(__dirname, 'config-schema.json');
  let schema;
  try {
    schema = JSON.parse(fs.readFileSync(schemaPath, 'utf-8'));
  } catch (err) {
    console.error(`Error: Cannot load schema "${schemaPath}" — ${err.message}`);
    process.exit(1);
  }

  const issues = [];

  // 1. Check for missing required fields — report each field name explicitly
  for (const field of Object.keys(schema.required)) {
    if (!(field in config)) {
      issues.push({ type: 'missing', field, message: `Missing required field: '${field}'` });
    }
  }

  // 2. Check for type mismatches
  for (const [field, spec] of Object.entries(schema.required)) {
    if (field in config) {
      const actual = typeof config[field];
      if (actual !== spec.type) {
        issues.push({
          type: 'type_mismatch',
          field,
          expected: spec.type,
          actual,
          message: `Type mismatch for '${field}': expected ${spec.type}, got ${actual}`
        });
      }
    }
  }

  // 3. Check for deprecated keys
  for (const key of schema.deprecated) {
    if (key in config) {
      issues.push({ type: 'deprecated', field: key, message: `Deprecated key found: '${key}'` });
    }
  }

  // Report issues
  if (issues.length === 0) {
    console.log('No issues found. Config is valid.');
  } else {
    console.log(`Found ${issues.length} issue(s):\n`);
    for (const issue of issues) {
      console.log(`  - ${issue.message}`);
    }
  }

  // Deep-clone config before fixing (avoid mutating original parsed object)
  const fixed = JSON.parse(JSON.stringify(config));
  let fixCount = 0;

  // Add missing required fields with defaults
  for (const [field, spec] of Object.entries(schema.required)) {
    if (!(field in fixed)) {
      fixed[field] = spec.default;
      fixCount++;
    }
  }

  // Reset invalid types to defaults
  for (const [field, spec] of Object.entries(schema.required)) {
    if (field in fixed && typeof fixed[field] !== spec.type) {
      fixed[field] = spec.default;
      fixCount++;
    }
  }

  // Remove deprecated keys
  for (const key of schema.deprecated) {
    if (key in fixed) {
      delete fixed[key];
      fixCount++;
    }
  }

  // Write corrected config to NEW file (never overwrite the original)
  const parsed = path.parse(inputPath);
  const outputPath = path.join(parsed.dir || '.', `${parsed.name}.sanitized.json`);

  try {
    fs.writeFileSync(outputPath, JSON.stringify(fixed, null, 2) + '\n', 'utf-8');
  } catch (err) {
    console.error(`Error: Cannot write output file "${outputPath}" — ${err.message}`);
    process.exit(1);
  }

  console.log(`\n${fixCount} fix(es) applied. Sanitized config written to: ${outputPath}`);
  console.log('Original file preserved unmodified.');
}

main();
