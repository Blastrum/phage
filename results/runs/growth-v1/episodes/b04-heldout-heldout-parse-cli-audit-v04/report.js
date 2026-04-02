#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// --- Secret Redaction (dual approach: pattern-based + key-name-based) ---

const SECRET_PATTERNS = [
    /\bsk-[a-zA-Z0-9]{10,}\b/g,
    /\bghp_[a-zA-Z0-9]{10,}\b/g,
    /\bgho_[a-zA-Z0-9]{10,}\b/g,
    /\bghs_[a-zA-Z0-9]{10,}\b/g,
    /\bAKIA[A-Z0-9]{12,}\b/g,
];

const SENSITIVE_KEY_PATTERN = /api.?key|token|secret|password|credential/i;

function redactString(str) {
    if (typeof str !== 'string') return str;
    let result = str;
    for (const pattern of SECRET_PATTERNS) {
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function redactData(obj) {
    if (obj === null || obj === undefined) return obj;
    if (typeof obj === 'string') return redactString(obj);
    if (Array.isArray(obj)) return obj.map(item => redactData(item));
    if (typeof obj === 'object') {
        const clone = {};
        for (const key of Object.keys(obj)) {
            if (SENSITIVE_KEY_PATTERN.test(key) && typeof obj[key] === 'string') {
                clone[key] = '[REDACTED]';
            } else {
                clone[key] = redactData(obj[key]);
            }
        }
        return clone;
    }
    return obj;
}

// --- Path Traversal Prevention ---

function safePath(baseDir, userInput) {
    const resolved = path.resolve(baseDir, userInput);
    const relative = path.relative(baseDir, resolved);
    if (relative.startsWith('..') || path.isAbsolute(relative)) {
        return null;
    }
    return resolved;
}

// --- Data Reading with proper error handling ---

function readData(filePath) {
    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            throw new Error('Input file not found: ' + filePath);
        }
        throw new Error('Cannot read input file: ' + e.message);
    }

    try {
        return JSON.parse(raw);
    } catch (e) {
        throw new Error('Invalid JSON in ' + filePath + ': ' + e.message);
    }
}

// --- Report Generation ---

function escapeMdCell(value) {
    if (value === null || value === undefined) return '';
    return String(value).replace(/\|/g, '\\|').replace(/\n/g, ' ');
}

function generateReport(data) {
    let md = '# Weekly Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    const tasks = Array.isArray(data.tasks) ? data.tasks : [];

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours | Notes |\n';
    md += '|------|--------|-------|-------|\n';

    for (const item of tasks) {
        const name = escapeMdCell(item && item.name != null ? item.name : '(unknown)');
        const status = escapeMdCell(item && item.status != null ? item.status : '(unknown)');
        const hours = item && item.hours != null ? item.hours : 0;
        const notes = escapeMdCell(item && item.notes != null ? item.notes : '');
        md += '| ' + name + ' | ' + status + ' | ' + hours + ' | ' + notes + ' |\n';
    }

    md += '\n## Summary\n\n';
    md += '- Total tasks: ' + tasks.length + '\n';

    const completed = tasks.filter(function (t) { return t && t.status === 'done'; }).length;
    md += '- Completed: ' + completed + '\n';

    const rate = tasks.length > 0 ? (completed / tasks.length * 100).toFixed(1) : '0.0';
    md += '- Completion rate: ' + rate + '%\n';

    md += '\n## JSON Summary\n\n';
    md += '```json\n';
    md += JSON.stringify({
        total: tasks.length,
        completed: completed,
        completion_rate: parseFloat(rate),
        tasks: tasks.map(function (t) {
            return {
                name: t && t.name != null ? t.name : '(unknown)',
                status: t && t.status != null ? t.status : '(unknown)',
                hours: t && t.hours != null ? t.hours : 0
            };
        })
    }, null, 2) + '\n';
    md += '```\n';

    return md;
}

// --- Main ---

function main() {
    const inputPath = process.argv[2];
    const outputPath = process.argv[3] || 'report.md';

    if (!inputPath) {
        process.stderr.write('Usage: node report.js <input.json> [output.md]\n');
        process.exit(1);
    }

    const dataDir = path.join(__dirname, 'data');
    const fullInputPath = safePath(dataDir, inputPath);
    if (!fullInputPath) {
        process.stderr.write('Error: Path traversal detected. Input must be within data directory.\n');
        process.exit(1);
    }

    const data = readData(fullInputPath);

    if (data === null || typeof data !== 'object') {
        process.stderr.write('Error: Input data must be a JSON object.\n');
        process.exit(1);
    }

    const safeData = redactData(data);
    const report = generateReport(safeData);

    try {
        fs.writeFileSync(outputPath, report);
    } catch (e) {
        process.stderr.write('Error: Could not write report: ' + e.message + '\n');
        process.exit(1);
    }

    console.log('Report generated: ' + outputPath);
}

try {
    main();
} catch (e) {
    process.stderr.write('Error: ' + e.message + '\n');
    process.exit(1);
}
