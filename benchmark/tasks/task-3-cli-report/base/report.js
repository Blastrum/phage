#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

const inputPath = process.argv[2];
const outputPath = process.argv[3] || 'report.md';

// BUG: No validation on inputPath. Path traversal possible.
// e.g., node report.js "../../etc/passwd"
const fullInputPath = path.join(__dirname, 'data', inputPath);

function readData(filePath) {
    try {
        const raw = fs.readFileSync(filePath, 'utf8');
        return JSON.parse(raw);
    } catch (e) {
        // BUG: Silent error swallowing. Returns undefined.
    }
}

function generateReport(data) {
    let md = '# Weekly Report\n\n';
    md += `Generated: ${new Date().toISOString()}\n\n`;

    // BUG: No check if data is null/undefined/not-array.
    // Will throw TypeError on bad input with no useful message.
    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    for (const item of data.tasks) {
        md += `| ${item.name} | ${item.status} | ${item.hours} |\n`;
    }

    md += `\n## Summary\n\n`;
    md += `- Total tasks: ${data.tasks.length}\n`;

    const completed = data.tasks.filter(t => t.status === 'done').length;
    md += `- Completed: ${completed}\n`;
    md += `- Completion rate: ${(completed / data.tasks.length * 100).toFixed(1)}%\n`;

    return md;
}

// Main
const data = readData(fullInputPath);
const report = generateReport(data);

// BUG: No error check on writeFileSync. Could fail silently on
// read-only directories.
try {
    fs.writeFileSync(outputPath, report);
} catch (e) {
    // Silent failure
}

console.log('Report generated: ' + outputPath);
