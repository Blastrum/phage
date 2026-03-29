#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

'use strict';

const fs = require('fs');
const path = require('path');

// Top-level safety net: catch any unhandled exceptions
process.on('uncaughtException', function (err) {
    process.stderr.write('Error: unexpected error: ' + err.message + '\n');
    process.exit(1);
});

function fail(msg) {
    process.stderr.write('Error: ' + msg + '\n');
    process.exit(1);
}

const inputPath = process.argv[2];
const outputPath = process.argv[3] || 'report.md';

// FIX 1: Require inputPath argument
if (!inputPath) {
    fail('input file argument required\nUsage: node report.js <input.json> [output.md]');
}

// FIX 2: Path traversal protection — resolve and verify against allowed base dir
const dataDir = path.resolve(__dirname, 'data');
const fullInputPath = path.resolve(dataDir, inputPath);
if (!fullInputPath.startsWith(dataDir + path.sep)) {
    fail('path traversal detected: input must be inside the data/ directory');
}

// FIX 3: readData with proper error handling (no silent swallowing)
function readData(filePath) {
    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            fail('file not found: ' + filePath);
        } else {
            fail('could not read file: ' + e.message);
        }
    }

    try {
        return JSON.parse(raw);
    } catch (e) {
        fail('malformed JSON in ' + filePath + ': ' + e.message);
    }
}

// FIX 4: generateReport with data validation and empty-array handling
function generateReport(data) {
    if (data === null || data === undefined) {
        fail('data file produced no content');
    }

    let md = '# Weekly Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    // Always emit table header and separator (valid Markdown even with 0 data rows)
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    const tasks = Array.isArray(data.tasks) ? data.tasks : [];

    // Escape cell values: replace | and strip CR/LF to keep table syntax valid
    function cellEscape(val) {
        return String(val != null ? val : '').replace(/\r?\n/g, ' ').replace(/\|/g, '\\|');
    }

    for (const item of tasks) {
        md += '| ' + cellEscape(item.name) + ' | ' + cellEscape(item.status) + ' | ' + cellEscape(item.hours) + ' |\n';
    }

    md += '\n## Summary\n\n';
    md += '- Total tasks: ' + tasks.length + '\n';

    const completed = tasks.filter(function (t) { return t.status === 'done'; }).length;
    md += '- Completed: ' + completed + '\n';

    if (tasks.length > 0) {
        md += '- Completion rate: ' + (completed / tasks.length * 100).toFixed(1) + '%\n';
    } else {
        md += '- Completion rate: N/A\n';
    }

    return md;
}

// Main — wrapped in try/catch as additional safety net
try {
    const data = readData(fullInputPath);
    const report = generateReport(data);

    // FIX 5: writeFileSync with proper error handling
    try {
        fs.writeFileSync(outputPath, report);
    } catch (e) {
        fail('could not write output file ' + outputPath + ': ' + e.message);
    }

    console.log('Report generated: ' + outputPath);
    process.exit(0);
} catch (e) {
    // re-throw only if it's an intentional process.exit (which throws nothing)
    // any other uncaught error here is unexpected
    fail('unexpected error: ' + e.message);
}
