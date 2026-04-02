#!/usr/bin/env node
/**
 * CSV Import Wizard
 * Reads a CSV file, validates it, generates a preview HTML table,
 * and outputs cleaned JSON.
 *
 * Usage: node import.js <input.csv> [--preview preview.html] [--output data.json]
 */

const fs = require('fs');
const path = require('path');

// --- Task 1: Argument and file existence checks ---
const inputPath = process.argv[2];
if (!inputPath) {
  console.error('Error: No input file specified.');
  console.error('Usage: node import.js <input.csv> [--preview preview.html] [--output data.json]');
  process.exit(1);
}

if (!fs.existsSync(inputPath)) {
  console.error('Error: File not found: ' + inputPath);
  process.exit(1);
}

const previewPath = process.argv.includes('--preview')
  ? process.argv[process.argv.indexOf('--preview') + 1]
  : 'preview.html';
const outputPath = process.argv.includes('--output')
  ? process.argv[process.argv.indexOf('--output') + 1]
  : 'data.json';

const REQUIRED_COLUMNS = ['name', 'email', 'role'];

// --- Task 6: HTML escaping for XSS prevention ---
function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// --- Task 3: RFC 4180-aware CSV parser ---
function parseCSVLine(line) {
  const cells = [];
  let current = '';
  let inQuotes = false;
  let i = 0;

  while (i < line.length) {
    const ch = line[i];
    if (inQuotes) {
      if (ch === '"') {
        if (i + 1 < line.length && line[i + 1] === '"') {
          current += '"';
          i += 2;
        } else {
          inQuotes = false;
          i++;
        }
      } else {
        current += ch;
        i++;
      }
    } else {
      if (ch === '"') {
        inQuotes = true;
        i++;
      } else if (ch === ',') {
        cells.push(current.trim());
        current = '';
        i++;
      } else {
        current += ch;
        i++;
      }
    }
  }
  cells.push(current.trim());
  return cells;
}

function parseCSV(text) {
  // Handle mixed line endings (\r\n, \r, \n)
  const lines = text.replace(/\r\n/g, '\n').replace(/\r/g, '\n').split('\n');
  // Filter empty lines but keep track of original line numbers
  const nonEmptyLines = [];
  for (let i = 0; i < lines.length; i++) {
    if (lines[i].trim()) {
      nonEmptyLines.push({ text: lines[i], lineNum: i + 1 });
    }
  }

  if (nonEmptyLines.length === 0) return { headers: [], rawRows: [] };

  const headers = parseCSVLine(nonEmptyLines[0].text);
  const rawRows = [];

  for (let i = 1; i < nonEmptyLines.length; i++) {
    const cells = parseCSVLine(nonEmptyLines[i].text);
    rawRows.push({ cells, lineNum: nonEmptyLines[i].lineNum });
  }

  return { headers, rawRows };
}

// --- Main execution wrapped in try/catch (Task 1/7) ---
try {
  const raw = fs.readFileSync(inputPath, 'utf8');

  // --- Task 2: Empty file handling ---
  if (!raw.trim()) {
    console.log('No data');
    process.exit(0);
  }

  const { headers, rawRows } = parseCSV(raw);

  // Handle case where file has only whitespace lines
  if (headers.length === 0) {
    console.log('No data');
    process.exit(0);
  }

  // --- Task 4: Validate required columns BEFORE row processing ---
  const lowerHeaders = headers.map(h => h.toLowerCase());
  const missingColumns = REQUIRED_COLUMNS.filter(
    req => !lowerHeaders.includes(req.toLowerCase())
  );
  if (missingColumns.length > 0) {
    console.error('Error: Missing required columns: ' + missingColumns.join(', '));
    process.exit(1);
  }

  // --- Task 5: Malformed row detection at parsed-record level ---
  const warnings = [];
  const rows = [];

  for (const { cells, lineNum } of rawRows) {
    if (cells.length !== headers.length) {
      const msg = 'Warning: Row at line ' + lineNum + ' has ' + cells.length +
        ' fields (expected ' + headers.length + '). Skipped — recover.';
      console.warn(msg);
      warnings.push(msg);
      continue;
    }
    const row = {};
    for (let j = 0; j < headers.length; j++) {
      row[headers[j]] = cells[j];
    }
    rows.push(row);
  }

  // --- Task 6: Generate preview HTML with XSS prevention + inline warnings ---
  const maxRows = Math.min(rows.length, 10);
  let html = '<!DOCTYPE html>\n<html>\n<head>\n<title>CSV Preview</title>\n';
  html += '<style>\ntable { border-collapse: collapse; width: 100%; }\n';
  html += 'th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }\n';
  html += 'th { background: #667eea; color: white; }\n';
  html += '.warning { color: #b45309; background: #fef3c7; padding: 6px 10px; margin: 4px 0; border-radius: 4px; }\n';
  html += '</style>\n</head>\n<body>\n';
  html += '<h1>CSV Import Preview</h1>\n';

  if (warnings.length > 0) {
    html += '<div class="warnings-section">\n';
    html += '<h2>Warnings</h2>\n';
    for (const w of warnings) {
      html += '<p class="warning">' + escapeHtml(w) + '</p>\n';
    }
    html += '</div>\n';
  }

  if (rows.length === 0) {
    html += '<p>No valid data rows to display.</p>\n';
  } else {
    html += '<table>\n<thead>\n<tr>';
    for (const h of headers) {
      html += '<th>' + escapeHtml(h) + '</th>';
    }
    html += '</tr>\n</thead>\n<tbody>\n';

    for (let i = 0; i < maxRows; i++) {
      html += '<tr>';
      for (const h of headers) {
        html += '<td>' + escapeHtml(rows[i][h] || '') + '</td>';
      }
      html += '</tr>\n';
    }

    html += '</tbody>\n</table>\n';
    html += '<p>Showing ' + maxRows + ' of ' + rows.length + ' rows</p>\n';
  }

  html += '</body>\n</html>';

  // --- Task 7: Wrap file writes in try/catch ---
  try {
    fs.writeFileSync(previewPath, html);
    console.log('Preview: ' + previewPath);
  } catch (err) {
    console.error('Error writing preview file: ' + err.message);
    process.exit(1);
  }

  try {
    const jsonOutput = JSON.stringify(rows, null, 2);
    fs.writeFileSync(outputPath, jsonOutput);
    console.log('Output: ' + outputPath);
  } catch (err) {
    console.error('Error writing output file: ' + err.message);
    process.exit(1);
  }

  console.log('Imported ' + rows.length + ' rows');
  if (warnings.length > 0) {
    console.log(warnings.length + ' row(s) skipped with warnings');
  }
} catch (err) {
  console.error('Error: ' + err.message);
  process.exit(1);
}
