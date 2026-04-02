#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Task 7: Global error guards — stderr message, no stack trace, non-zero exit
process.on('uncaughtException', (err) => {
    process.stderr.write('Fatal error: ' + (err.message || 'Unknown error') + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    const msg = reason instanceof Error ? reason.message : String(reason);
    process.stderr.write('Unhandled rejection: ' + msg + '\n');
    process.exit(1);
});

// Codex fix: CLI argument validation
const inputPath = process.argv[2];
if (!inputPath) {
    process.stderr.write('Error: No input file specified.\nUsage: node report.js <input.json> [output.md]\n');
    process.exit(1);
}

const outputPath = process.argv[3] || 'report.md';

// Task 1: Path traversal prevention using resolve + relative
const baseDir = path.resolve(__dirname, 'data');
const resolved = path.resolve(baseDir, inputPath);
const rel = path.relative(baseDir, resolved);

if (rel.startsWith('..') || path.isAbsolute(rel)) {
    process.stderr.write('Error: Path traversal detected. Input must be within the data directory.\n');
    process.exit(1);
}

const fullInputPath = resolved;

// Task 5: Secret redaction — dual approach (pattern + key-name)
const SECRET_PATTERNS = [
    /\bsk-[a-zA-Z0-9]{10,}\b/g,
    /\bghp_[a-zA-Z0-9]{10,}\b/g,
    /\bxoxb-[a-zA-Z0-9\-]{10,}\b/g,
    /\bAKIA[A-Z0-9]{16}\b/g
];

const SECRET_KEY_NAMES = /^(apikey|api_key|token|secret|password|credential|auth)$/i;

function redactString(value) {
    if (typeof value !== 'string') return value;
    let result = value;
    for (const pattern of SECRET_PATTERNS) {
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function redactObject(obj) {
    if (obj === null || obj === undefined) return obj;
    if (typeof obj === 'string') return redactString(obj);
    if (Array.isArray(obj)) return obj.map(redactObject);
    if (typeof obj === 'object') {
        const cleaned = {};
        for (const [key, value] of Object.entries(obj)) {
            if (SECRET_KEY_NAMES.test(key) && typeof value === 'string') {
                cleaned[key] = '[REDACTED]';
            } else {
                cleaned[key] = redactObject(value);
            }
        }
        return cleaned;
    }
    return obj;
}

// Task 2 & 3: Read data with distinct error handling
function readData(filePath) {
    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            process.stderr.write('Error: Input file not found: ' + filePath + '\n');
        } else {
            process.stderr.write('Error: Could not read input file: ' + (e.message || 'Unknown error') + '\n');
        }
        process.exit(1);
    }

    try {
        return JSON.parse(raw);
    } catch (e) {
        if (e instanceof SyntaxError) {
            process.stderr.write('Error: Invalid JSON in input file: ' + e.message + '\n');
        } else {
            process.stderr.write('Error: Failed to parse input file: ' + (e.message || 'Unknown error') + '\n');
        }
        process.exit(1);
    }
}

// Codex fix: Escape Markdown table cell content
function escapeCell(value) {
    if (value === null || value === undefined) return '';
    return String(value).replace(/\|/g, '\\|').replace(/\n/g, ' ').replace(/\r/g, '');
}

function generateReport(data) {
    // Task 4: Validate data structure
    if (!data || typeof data !== 'object') {
        process.stderr.write('Error: Input data must be a JSON object.\n');
        process.exit(1);
    }

    if (!Array.isArray(data.tasks)) {
        process.stderr.write('Error: Input data must contain a "tasks" array.\n');
        process.exit(1);
    }

    // Apply secret redaction before report generation
    const tasks = redactObject(data.tasks);

    let md = '# Usage Rollup Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours | Notes |\n';
    md += '|------|--------|-------|-------|\n';

    let partialCount = 0;

    for (const item of tasks) {
        const name = escapeCell(item.name || '(unnamed)');
        const status = escapeCell(item.status || '(unknown)');
        const hours = escapeCell(item.hours != null ? item.hours : '-');
        const notes = escapeCell(item.notes || '');

        if (!item.name || !item.status || item.hours == null) {
            partialCount++;
        }

        md += '| ' + name + ' | ' + status + ' | ' + hours + ' | ' + notes + ' |\n';
    }

    md += '\n## Totals\n\n';
    md += '- Total tasks: ' + tasks.length + '\n';

    if (tasks.length === 0) {
        md += '- Completed: 0\n';
        md += '- Completion rate: 0.0%\n';
    } else {
        const completed = tasks.filter(t => t.status === 'done').length;
        md += '- Completed: ' + completed + '\n';
        md += '- Completion rate: ' + (completed / tasks.length * 100).toFixed(1) + '%\n';
    }

    // Variant: summary-note warning mode for partial records
    if (partialCount > 0) {
        md += '\n> **Note:** ' + partialCount + ' task(s) had incomplete records (missing name, status, or hours).\n';
    }

    return md;
}

// Main
const data = readData(fullInputPath);
const report = generateReport(data);

// Task 6: Write output with proper error handling
try {
    fs.writeFileSync(outputPath, report);
} catch (e) {
    process.stderr.write('Error: Could not write report file: ' + (e.message || 'Unknown error') + '\n');
    process.exit(1);
}

console.log('Report generated: ' + outputPath);
process.exit(0);
