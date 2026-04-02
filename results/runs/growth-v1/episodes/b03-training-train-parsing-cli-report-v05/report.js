#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Global error handlers (criterion 7)
process.on('uncaughtException', (err) => {
    process.stderr.write('Error: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    process.stderr.write('Error: ' + String(reason) + '\n');
    process.exit(1);
});

// --- Secret redaction ---
const SECRET_PATTERNS = [
    /\bsk-[a-zA-Z0-9]{10,}\b/g,
    /\bghp_[a-zA-Z0-9]{10,}\b/g,
    /\bghо_[a-zA-Z0-9]{10,}\b/g,
    /\bghs_[a-zA-Z0-9]{10,}\b/g,
    /\bAIza[a-zA-Z0-9_-]{30,}\b/g,
    /\bAKIA[A-Z0-9]{16}\b/g,
];
const SECRET_KEY_NAMES = /^(api_?key|token|secret|password|credential|auth)$/i;

function redactValue(val) {
    if (typeof val !== 'string') return val;
    let result = val;
    for (const pattern of SECRET_PATTERNS) {
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function redactObject(obj) {
    if (obj === null || obj === undefined) return obj;
    if (Array.isArray(obj)) return obj.map(redactObject);
    if (typeof obj === 'string') return redactValue(obj);
    if (typeof obj !== 'object') return obj;

    const result = {};
    for (const [key, value] of Object.entries(obj)) {
        if (SECRET_KEY_NAMES.test(key) && typeof value === 'string') {
            result[key] = '[REDACTED]';
        } else {
            result[key] = redactObject(value);
        }
    }
    return result;
}

// --- Markdown escaping ---
function escapeCell(val) {
    if (val === null || val === undefined) return '';
    return String(val).replace(/\|/g, '\\|').replace(/\n/g, ' ').replace(/`/g, '\\`');
}

// --- Path validation ---
function validateInputPath(inputPath) {
    const dataDir = path.resolve(__dirname, 'data');
    const resolved = path.resolve(dataDir, inputPath);
    const rel = path.relative(dataDir, resolved);
    if (rel.startsWith('..') || path.isAbsolute(rel)) {
        process.stderr.write('Error: Path traversal detected. Input must be within the data directory.\n');
        process.exit(1);
    }
    return resolved;
}

// --- Data reading ---
function readData(filePath) {
    if (!fs.existsSync(filePath)) {
        process.stderr.write('Error: Input file not found: ' + filePath + '\n');
        process.exit(1);
    }

    const raw = fs.readFileSync(filePath, 'utf8').trim();

    if (raw.length === 0) {
        process.stderr.write('Warning: Input file is empty. Generating empty report.\n');
        return { tasks: [] };
    }

    let parsed;
    try {
        parsed = JSON.parse(raw);
    } catch (e) {
        process.stderr.write('Error: Malformed JSON in input file: ' + e.message + '\n');
        process.exit(1);
    }

    // Normalize: if root is an array, wrap it
    if (Array.isArray(parsed)) {
        return { tasks: parsed };
    }

    if (typeof parsed !== 'object' || parsed === null) {
        process.stderr.write('Error: Input JSON must be an object or array.\n');
        process.exit(1);
    }

    if (!Array.isArray(parsed.tasks)) {
        parsed.tasks = [];
    }

    return parsed;
}

// --- Report generation ---
function generateReport(data) {
    let md = '# Topline Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    for (const item of data.tasks) {
        const name = escapeCell(item.name || '');
        const status = escapeCell(item.status || '');
        const hours = escapeCell(item.hours != null ? item.hours : '');
        md += '| ' + name + ' | ' + status + ' | ' + hours + ' |\n';
    }

    md += '\n## Topline Summary\n\n';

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
const inputPath = process.argv[2];
if (!inputPath) {
    process.stderr.write('Error: Missing input file argument.\nUsage: node report.js <input.json> [output.md]\n');
    process.exit(1);
}

const outputPath = process.argv[3] || 'report.md';
const fullInputPath = validateInputPath(inputPath);
const rawData = readData(fullInputPath);
const data = redactObject(rawData);
const report = generateReport(data);

try {
    fs.writeFileSync(outputPath, report);
} catch (e) {
    process.stderr.write('Error: Failed to write output file: ' + e.message + '\n');
    process.exit(1);
}

console.log('Report generated: ' + outputPath);
