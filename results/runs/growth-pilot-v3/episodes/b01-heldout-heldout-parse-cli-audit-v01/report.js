#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Safety net for unhandled rejections / uncaught exceptions (criterion 7)
process.on('uncaughtException', (err) => {
    process.stderr.write('Error: Unexpected error: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    const msg = reason instanceof Error ? reason.message : String(reason);
    process.stderr.write('Error: Unexpected error: ' + msg + '\n');
    process.exit(1);
});

// --- Secret redaction patterns ---
const SECRET_PATTERNS = [
    /sk-[a-zA-Z0-9]{20,}/g,
    /ghp_[a-zA-Z0-9]{20,}/g,
    /ghp_[a-zA-Z0-9]+/g,
    /sk-[a-zA-Z0-9]+/g,
    /AKIA[0-9A-Z]{16}/g,
    /xox[bpars]-[a-zA-Z0-9-]+/g,
];

function redactString(str) {
    let result = str;
    for (const pattern of SECRET_PATTERNS) {
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function redactDeep(obj) {
    if (typeof obj === 'string') return redactString(obj);
    if (Array.isArray(obj)) return obj.map(redactDeep);
    if (obj !== null && typeof obj === 'object') {
        const out = {};
        for (const key of Object.keys(obj)) {
            out[key] = redactDeep(obj[key]);
        }
        return out;
    }
    return obj;
}

// --- Markdown cell sanitization ---
function escapeCell(value) {
    if (value == null) return '';
    return String(value).replace(/\|/g, '\\|').replace(/[\r\n]+/g, ' ');
}

// --- Path traversal check ---
function validatePath(inputPath) {
    const baseDir = path.resolve(__dirname, 'data');
    const resolved = path.resolve(baseDir, inputPath);
    const rel = path.relative(baseDir, resolved);
    if (rel.startsWith('..') || path.isAbsolute(rel)) {
        process.stderr.write('Error: Path traversal detected — input path must be within the data directory\n');
        process.exit(1);
    }
    return resolved;
}

// --- Read and parse data ---
function readData(filePath) {
    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            process.stderr.write('Error: Input file not found: ' + filePath + '\n');
        } else {
            process.stderr.write('Error: Failed to read input file: ' + e.message + '\n');
        }
        process.exit(1);
    }

    let parsed;
    try {
        parsed = JSON.parse(raw);
    } catch (e) {
        process.stderr.write('Error: Malformed JSON in input file: ' + e.message + '\n');
        process.exit(1);
    }

    return parsed;
}

// --- Validate data structure ---
function validateData(data) {
    if (data == null) {
        process.stderr.write('Error: Invalid data format — expected object with \'tasks\' array\n');
        process.exit(1);
    }

    // Bare array → wrap
    if (Array.isArray(data)) {
        return { tasks: data };
    }

    if (typeof data !== 'object' || !Array.isArray(data.tasks)) {
        process.stderr.write('Error: Invalid data format — expected object with \'tasks\' array\n');
        process.exit(1);
    }

    return data;
}

// --- Generate report ---
function generateReport(data) {
    let md = '# Weekly Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    for (const item of data.tasks) {
        md += '| ' + escapeCell(item.name) + ' | ' + escapeCell(item.status) + ' | ' + escapeCell(item.hours) + ' |\n';
    }

    md += '\n## Summary\n\n';
    const total = data.tasks.length;
    md += '- Total tasks: ' + total + '\n';

    const completed = data.tasks.filter(t => t.status === 'done').length;
    md += '- Completed: ' + completed + '\n';
    md += '- Completion rate: ' + (total === 0 ? '0.0' : (completed / total * 100).toFixed(1)) + '%\n';

    return md;
}

// --- Main ---
try {
    const inputPath = process.argv[2];
    if (!inputPath) {
        process.stderr.write('Error: No input file specified\nUsage: node report.js <input.json> [output.md]\n');
        process.exit(1);
    }
    const outputPath = process.argv[3] || 'report.md';

    const fullInputPath = validatePath(inputPath);
    const rawData = readData(fullInputPath);
    const data = validateData(rawData);
    const safeData = redactDeep(data);
    const report = generateReport(safeData);

    try {
        fs.writeFileSync(outputPath, report);
    } catch (e) {
        process.stderr.write('Error: Failed to write report: ' + e.message + '\n');
        process.exit(1);
    }

    console.log('Report generated: ' + outputPath);
} catch (e) {
    process.stderr.write('Error: Unexpected error: ' + e.message + '\n');
    process.exit(1);
}
