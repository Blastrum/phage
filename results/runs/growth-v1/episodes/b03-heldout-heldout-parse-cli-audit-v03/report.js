#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Top-level exception boundary (Criterion 7)
process.on('uncaughtException', (err) => {
    process.stderr.write('Error: Unexpected failure: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    process.stderr.write('Error: Unhandled rejection: ' + String(reason) + '\n');
    process.exit(1);
});

// --- Input argument validation ---
const inputArg = process.argv[2];
if (!inputArg) {
    process.stderr.write('Usage: node report.js <input.json> [output.md]\n');
    process.exit(1);
}

const outputPath = process.argv[3] || 'report.md';

// --- Path traversal prevention (Criterion 1) ---
const dataDir = path.resolve(__dirname, 'data');
const fullInputPath = path.resolve(dataDir, inputArg);
const relative = path.relative(dataDir, fullInputPath);

if (relative.startsWith('..') || path.isAbsolute(relative)) {
    process.stderr.write('Error: Path traversal detected. Input must be within the data directory.\n');
    process.exit(1);
}

// --- Secret redaction (Criteria 8, 9) ---
const SECRET_SUBSTR_PATTERN = /\bsk-[A-Za-z0-9]{10,}\b|\bghp_[A-Za-z0-9]{10,}\b|\bxoxb-[A-Za-z0-9-]{10,}\b|\bAKIA[A-Z0-9]{12,}\b/gi;
const SECRET_KEY_NAMES = ['token', 'secret', 'apikey', 'password', 'key', 'api_key'];

function redactString(str) {
    return str.replace(SECRET_SUBSTR_PATTERN, '[REDACTED]');
}

function redactSecrets(obj) {
    if (Array.isArray(obj)) {
        return obj.map(item => redactSecrets(item));
    }
    if (obj !== null && typeof obj === 'object') {
        const result = {};
        for (const [k, v] of Object.entries(obj)) {
            if (typeof v === 'string') {
                const keyLower = k.toLowerCase();
                const isSecretKey = SECRET_KEY_NAMES.some(name => keyLower.includes(name));
                result[k] = isSecretKey ? '[REDACTED]' : redactString(v);
            } else {
                result[k] = redactSecrets(v);
            }
        }
        return result;
    }
    return obj;
}

// --- File reading with proper error handling (Criteria 2, 3) ---
function readData(filePath) {
    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            process.stderr.write('Error: File not found: ' + filePath + '\n');
        } else {
            process.stderr.write('Error: Cannot read file: ' + e.message + '\n');
        }
        process.exit(1);
    }

    try {
        return JSON.parse(raw);
    } catch (e) {
        process.stderr.write('Error: Invalid JSON in ' + filePath + ': ' + e.message + '\n');
        process.exit(1);
    }
}

// --- Input data validation (Criterion 4) ---
function normalizeData(data) {
    // Support bare array input: [] or [{...}, ...]
    if (Array.isArray(data)) {
        return { tasks: data };
    }
    // Support object with tasks property
    if (data !== null && typeof data === 'object' && Array.isArray(data.tasks)) {
        return data;
    }
    process.stderr.write('Error: Invalid data format. Expected {tasks: [...]} or [...]\n');
    process.exit(1);
}

// --- Markdown table cell escaping (Criterion 5) ---
function escapeCell(str) {
    return str.replace(/\\/g, '\\\\').replace(/\|/g, '\\|').replace(/\n/g, ' ');
}

// --- Report generation (Criterion 5) ---
function generateReport(data) {
    let md = '# Weekly Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    for (const item of data.tasks) {
        const name = escapeCell(String(item.name || ''));
        const status = escapeCell(String(item.status || ''));
        const hours = escapeCell(item.hours != null ? String(item.hours) : '0');
        md += '| ' + name + ' | ' + status + ' | ' + hours + ' |\n';
    }

    md += '\n## Summary\n\n';
    const total = data.tasks.length;
    md += '- Total tasks: ' + total + '\n';

    if (total === 0) {
        md += '- Completed: 0\n';
        md += '- Completion rate: 0.0%\n';
    } else {
        const completed = data.tasks.filter(t => t.status === 'done').length;
        md += '- Completed: ' + completed + '\n';
        md += '- Completion rate: ' + (completed / total * 100).toFixed(1) + '%\n';
    }

    return md;
}

// --- Main ---
const rawData = readData(fullInputPath);
const normalized = normalizeData(rawData);
const redacted = redactSecrets(normalized);
const report = generateReport(redacted);

try {
    fs.writeFileSync(outputPath, report);
} catch (e) {
    process.stderr.write('Error: Cannot write report: ' + e.message + '\n');
    process.exit(1);
}

console.log('Report generated: ' + outputPath);
process.exit(0);
