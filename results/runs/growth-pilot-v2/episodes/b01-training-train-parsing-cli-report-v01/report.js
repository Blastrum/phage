#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Top-level exception handlers (Criterion 7)
process.on('uncaughtException', (err) => {
    process.stderr.write('Fatal error: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    process.stderr.write('Unhandled rejection: ' + String(reason) + '\n');
    process.exit(1);
});

const SECRET_PATTERNS = [
    /\bsk-[A-Za-z0-9_-]{4,}\b/g,
    /\bghp_[A-Za-z0-9]{4,}\b/g,
    /\bsk-proj-[A-Za-z0-9_-]{4,}\b/g,
    /\b[A-Za-z0-9]{8,}[-_]?(?:key|token|secret|api|password)[-_]?[A-Za-z0-9]*\b/gi,
    /\b(?:key|token|secret|api|password)[-_:]?\s*[A-Za-z0-9_-]{8,}\b/gi,
];

function redactSecrets(str) {
    if (typeof str !== 'string') return str;
    let result = str;
    for (const pattern of SECRET_PATTERNS) {
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function escapeMarkdownCell(str) {
    return String(str).replace(/\|/g, '\\|').replace(/\n/g, ' ').replace(/\r/g, '');
}

function fail(message) {
    process.stderr.write('Error: ' + message + '\n');
    process.exit(1);
}

const inputPath = process.argv[2];
const outputPath = process.argv[3] || 'report.md';

if (!inputPath) {
    fail('No input file specified. Usage: node report.js <input.json> [output.md]');
}

// Path traversal protection (Criterion 1)
const dataDir = path.resolve(__dirname, 'data');
const fullInputPath = path.resolve(dataDir, inputPath);
if (fullInputPath !== dataDir && !fullInputPath.startsWith(dataDir + path.sep)) {
    fail('Path traversal detected: input must be within the data/ directory');
}

function readData(filePath) {
    if (!fs.existsSync(filePath)) {
        fail('Input file not found: ' + filePath);
    }
    const raw = fs.readFileSync(filePath, 'utf8');
    try {
        return JSON.parse(raw);
    } catch (e) {
        fail('Malformed JSON in input file: ' + e.message);
    }
}

function generateReport(data) {
    // Validate data structure
    if (data == null || typeof data !== 'object') {
        fail('Invalid input: expected a JSON object with a "tasks" array');
    }

    let tasks;
    if (Array.isArray(data)) {
        tasks = data;
    } else if (Array.isArray(data.tasks)) {
        tasks = data.tasks;
    } else {
        fail('Invalid input: expected a "tasks" array in the JSON object');
    }

    let md = '# Weekly Report\n\n';
    md += `Generated: ${new Date().toISOString()}\n\n`;

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours | Notes |\n';
    md += '|------|--------|-------|-------|\n';

    for (const item of tasks) {
        const name = escapeMarkdownCell(redactSecrets(String(item.name || '')));
        const status = escapeMarkdownCell(redactSecrets(String(item.status || '')));
        const hours = escapeMarkdownCell(redactSecrets(String(item.hours != null ? item.hours : 0)));
        const notes = escapeMarkdownCell(redactSecrets(String(item.notes || '')));
        md += `| ${name} | ${status} | ${hours} | ${notes} |\n`;
    }

    md += '\n## Summary\n\n';
    const totalTasks = tasks.length;
    md += `- Total tasks: ${totalTasks}\n`;

    if (totalTasks === 0) {
        md += '- Completed: 0\n';
        md += '- Completion rate: 0.0%\n';
    } else {
        const completed = tasks.filter(t => t.status === 'done').length;
        md += `- Completed: ${completed}\n`;
        md += `- Completion rate: ${(completed / totalTasks * 100).toFixed(1)}%\n`;
    }

    return md;
}

// Main
const data = readData(fullInputPath);
const report = generateReport(data);

try {
    fs.writeFileSync(outputPath, report);
} catch (e) {
    fail('Failed to write report: ' + e.message);
}

console.log('Report generated: ' + outputPath);
