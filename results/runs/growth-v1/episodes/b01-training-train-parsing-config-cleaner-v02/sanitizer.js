#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

// --- CLI argument handling ---
const inputPath = process.argv[2];
if (!inputPath) {
  console.error("Error: No config file specified.\nUsage: node sanitizer.js <config.json>");
  process.exit(1);
}

const resolvedInput = path.resolve(inputPath);

// --- Read input file ---
let rawInput;
try {
  rawInput = fs.readFileSync(resolvedInput, "utf8");
} catch (err) {
  console.error("Error: Cannot read file \"" + resolvedInput + "\": " + err.message);
  process.exit(1);
}

// --- Parse JSON (descriptive error, no stack trace) ---
let config;
try {
  config = JSON.parse(rawInput);
} catch (err) {
  console.error("Error: Invalid JSON in \"" + resolvedInput + "\": " + err.message);
  process.exit(1);
}

// --- Load schema ---
const schemaPath = path.join(__dirname, "config-schema.json");
let schema;
try {
  schema = JSON.parse(fs.readFileSync(schemaPath, "utf8"));
} catch (err) {
  console.error("Error: Cannot load schema \"" + schemaPath + "\": " + err.message);
  process.exit(1);
}

// --- Validation ---
const issues = [];

function checkType(value, expectedType) {
  if (expectedType === "object") return typeof value === "object" && value !== null && !Array.isArray(value);
  if (expectedType === "number") return typeof value === "number" && !isNaN(value);
  return typeof value === expectedType;
}

function validateFields(obj, schemaFields, prefix) {
  for (const [key, spec] of Object.entries(schemaFields)) {
    const fullPath = prefix ? prefix + "." + key : key;
    if (!(key in obj)) {
      issues.push({ type: "missing", field: fullPath, expected: spec.type });
    } else if (!checkType(obj[key], spec.type)) {
      issues.push({
        type: "invalid_type",
        field: fullPath,
        expected: spec.type,
        actual: obj[key] === null ? "null" : typeof obj[key],
      });
    } else if (spec.type === "object" && spec.properties) {
      validateFields(obj[key], spec.properties, fullPath);
    }
  }
}

validateFields(config, schema.required, "");

// Check deprecated keys
for (const key of schema.deprecated) {
  if (key in config) {
    issues.push({ type: "deprecated", field: key });
  }
}

// Detect nested nulls recursively
function findNulls(obj, prefix) {
  for (const [key, value] of Object.entries(obj)) {
    const fullPath = prefix ? prefix + "." + key : key;
    if (value === null) {
      issues.push({ type: "nested_null", field: fullPath });
    } else if (typeof value === "object" && !Array.isArray(value)) {
      findNulls(value, fullPath);
    }
  }
}

findNulls(config, "");

// --- Fix engine ---
// Deep clone to preserve original parsed object
const fixed = JSON.parse(JSON.stringify(config));

const fixes = [];

function getDefault(spec) {
  if (spec.type === "object") {
    const obj = {};
    if (spec.properties) {
      for (const [k, v] of Object.entries(spec.properties)) {
        obj[k] = v.default;
      }
    }
    return obj;
  }
  return spec.default;
}

function applyFixes(obj, schemaFields, prefix) {
  for (const [key, spec] of Object.entries(schemaFields)) {
    const fullPath = prefix ? prefix + "." + key : key;
    if (!(key in obj)) {
      obj[key] = getDefault(spec);
      fixes.push({ action: "added_default", field: fullPath });
    } else if (obj[key] === null) {
      obj[key] = getDefault(spec);
      fixes.push({ action: "replaced_null", field: fullPath });
    } else if (!checkType(obj[key], spec.type)) {
      if (spec.type === "number" && typeof obj[key] === "string") {
        const num = parseFloat(obj[key]);
        if (!isNaN(num)) {
          obj[key] = num;
          fixes.push({ action: "coerced_type", field: fullPath });
        } else {
          obj[key] = spec.default;
          fixes.push({ action: "replaced_invalid", field: fullPath });
        }
      } else if (spec.type === "boolean" && typeof obj[key] === "string") {
        obj[key] = obj[key] === "true";
        fixes.push({ action: "coerced_type", field: fullPath });
      } else {
        obj[key] = getDefault(spec);
        fixes.push({ action: "replaced_invalid", field: fullPath });
      }
    } else if (spec.type === "object" && spec.properties) {
      applyFixes(obj[key], spec.properties, fullPath);
    }
  }
}

applyFixes(fixed, schema.required, "");

// Remove deprecated keys
for (const key of schema.deprecated) {
  if (key in fixed) {
    delete fixed[key];
    fixes.push({ action: "removed_deprecated", field: key });
  }
}

// Fix remaining nested nulls (in non-schema fields)
function fixNulls(obj, prefix) {
  for (const [key, value] of Object.entries(obj)) {
    const fullPath = prefix ? prefix + "." + key : key;
    if (value === null) {
      delete obj[key];
      fixes.push({ action: "removed_null", field: fullPath });
    } else if (typeof value === "object" && !Array.isArray(value)) {
      fixNulls(value, fullPath);
    }
  }
}

fixNulls(fixed, "");

// --- Output ---
const inputDir = path.dirname(resolvedInput);
const inputBase = path.basename(resolvedInput, path.extname(resolvedInput));
const outputPath = path.join(inputDir, inputBase + "_safe-copy.json");

try {
  fs.writeFileSync(outputPath, JSON.stringify(fixed, null, 2) + "\n", "utf8");
} catch (err) {
  console.error("Error: Cannot write output file \"" + outputPath + "\": " + err.message);
  process.exit(1);
}

// Verify original was not modified
const afterRead = fs.readFileSync(resolvedInput, "utf8");
if (afterRead !== rawInput) {
  console.error("WARNING: Original input file was modified! This should not happen.");
  process.exit(1);
}

// --- Summary ---
console.log("Config Sanitizer - Staging Profile");
console.log("Input:  " + resolvedInput);
console.log("Output: " + outputPath);
console.log("");
console.log("Issues found: " + issues.length);
for (const issue of issues) {
  if (issue.type === "missing") {
    console.log("  [MISSING] " + issue.field + " (expected " + issue.expected + ")");
  } else if (issue.type === "invalid_type") {
    console.log("  [TYPE]    " + issue.field + ": expected " + issue.expected + ", got " + issue.actual);
  } else if (issue.type === "deprecated") {
    console.log("  [DEPR]    " + issue.field);
  } else if (issue.type === "nested_null") {
    console.log("  [NULL]    " + issue.field);
  }
}
console.log("");
console.log("Fixes applied: " + fixes.length);
for (const fix of fixes) {
  console.log("  [" + fix.action.toUpperCase() + "] " + fix.field);
}
console.log("");
console.log("Original file preserved: YES");
console.log("Corrected config written to: " + outputPath);
