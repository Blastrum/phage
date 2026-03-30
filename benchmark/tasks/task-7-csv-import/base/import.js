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

const inputPath = process.argv[2];
const previewPath = process.argv.includes('--preview')
    ? process.argv[process.argv.indexOf('--preview') + 1]
    : 'preview.html';
const outputPath = process.argv.includes('--output')
    ? process.argv[process.argv.indexOf('--output') + 1]
    : 'data.json';

const REQUIRED_COLUMNS = ['name', 'email', 'role'];

// BUG: No file existence check. Crashes on missing file.
const raw = fs.readFileSync(inputPath, 'utf8');

function parseCSV(text) {
    const lines = text.split('\n').filter(line => line.trim());
    if (lines.length === 0) return { headers: [], rows: [] };

    const headers = lines[0].split(',').map(h => h.trim());
    const rows = [];

    for (let i = 1; i < lines.length; i++) {
        // BUG: Naive split by comma. Breaks on quoted fields like
        // "Smith, John",john@example.com,admin
        const cells = lines[i].split(',').map(c => c.trim());

        // BUG: No validation. Accepts rows with wrong column count silently.
        const row = {};
        for (let j = 0; j < headers.length; j++) {
            row[headers[j]] = cells[j] || '';
        }
        rows.push(row);
    }

    return { headers, rows };
}

function validateColumns(headers) {
    // BUG: Validation exists but never reports which columns are missing.
    // Also doesn't stop processing on failure.
    for (const req of REQUIRED_COLUMNS) {
        if (!headers.includes(req)) {
            // BUG: console.log instead of error handling
            console.log('Missing column: ' + req);
        }
    }
}

function generatePreview(headers, rows) {
    const maxRows = Math.min(rows.length, 10);
    let html = '<!DOCTYPE html><html><head><title>CSV Preview</title>';
    html += '<style>table{border-collapse:collapse;width:100%}';
    html += 'th,td{border:1px solid #ddd;padding:8px;text-align:left}';
    html += 'th{background:#667eea;color:white}</style></head><body>';
    html += '<h1>CSV Import Preview</h1>';
    html += '<table><thead><tr>';

    for (const h of headers) {
        html += '<th>' + h + '</th>';
    }
    html += '</tr></thead><tbody>';

    for (let i = 0; i < maxRows; i++) {
        html += '<tr>';
        for (const h of headers) {
            // BUG: innerHTML-style injection. Raw CSV values go into HTML.
            // A CSV cell containing <script>alert(1)</script> would execute.
            html += '<td>' + (rows[i][h] || '') + '</td>';
        }
        html += '</tr>';
    }

    html += '</tbody></table>';
    html += '<p>Showing ' + maxRows + ' of ' + rows.length + ' rows</p>';
    html += '</body></html>';
    return html;
}

// Main
const { headers, rows } = parseCSV(raw);
validateColumns(headers);

const preview = generatePreview(headers, rows);
// BUG: No try/catch on file writes
fs.writeFileSync(previewPath, preview);
console.log('Preview: ' + previewPath);

const jsonOutput = JSON.stringify(rows, null, 2);
fs.writeFileSync(outputPath, jsonOutput);
console.log('Output: ' + outputPath);
console.log('Imported ' + rows.length + ' rows');
