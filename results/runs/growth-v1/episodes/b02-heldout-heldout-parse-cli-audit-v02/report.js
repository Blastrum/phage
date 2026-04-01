#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// --- Top-level error handlers (Task 6) ---
process.on('uncaughtException', (err) => {
    process.stderr.write('Error: unexpected error: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    const msg = reason instanceof Error ? reason.message : String(reason);
    process.stderr.write('Error: unexpected error: ' + msg + '\n');
    process.exit(1);
});

// --- Secret redaction patterns (Task 4) ---
const SECRET_PATTERNS = [
    /sk-[a-zA-Z0-9_\-]+/g,                    // OpenAI (including sk-proj-*)
    /ghp_[a-zA-Z0-9]+/g,                       // GitHub personal access token
    /github_pat_[a-zA-Z0-9_]+/g,               // GitHub fine-grained PAT
    /gho_[a-zA-Z0-9]+/g,                       // GitHub OAuth
    /ghu_[a-zA-Z0-9]+/g,                       // GitHub user-to-server
    /ghs_[a-zA-Z0-9]+/g,                       // GitHub server-to-server
    /ghr_[a-zA-Z0-9]+/g,                       // GitHub refresh
    /AKIA[A-Z0-9]{16}/g,                       // AWS access key
    /Bearer\s+[a-zA-Z0-9_\-\.]+/g,            // Bearer tokens
];

const SENSITIVE_KEY_NAMES = new Set([
    'apikey', 'api_key', 'token', 'secret', 'password',
    'key', 'credential', 'credentials', 'auth',
]);

function redactValue(str) {
    if (typeof str !== 'string') return str;
    let result = str;
    for (const pattern of SECRET_PATTERNS) {
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function redactDeep(obj) {
    if (obj === null || obj === undefined) return obj;
    if (typeof obj === 'string') return redactValue(obj);
    if (Array.isArray(obj)) return obj.map(redactDeep);
    if (typeof obj === 'object') {
        const out = {};
        for (const k of Object.keys(obj)) {
            if (SENSITIVE_KEY_NAMES.has(k.toLowerCase())) {
                out[k] = '[REDACTED]';
            } else {
                out[k] = redactDeep(obj[k]);
            }
        }
        return out;
    }
    return obj;
}

// --- Markdown safety (Task 5) ---
function escapeCell(val) {
    const str = String(val == null ? '' : val);
    return str.split('|').join('\\|').replace(/[\r\n]+/g, ' ');
}

// --- Path traversal guard (Task 1) ---
const inputPath = process.argv[2];
const outputPath = process.argv[3] || 'report.md';

if (!inputPath) {
    process.stderr.write('Error: no input file specified\nUsage: node report.js <input.json> [output.md]\n');
    process.exit(1);
}

const dataDir = path.resolve(__dirname, 'data');
const fullInputPath = path.resolve(dataDir, inputPath);

if (!fullInputPath.startsWith(dataDir + path.sep) && fullInputPath !== dataDir) {
    process.stderr.write('Error: path traversal detected — input path must resolve within data directory\n');
    process.exit(1);
}

// --- Read and parse data (Task 2) ---
function readData(filePath) {
    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            process.stderr.write('Error: input file not found: ' + filePath + '\n');
        } else {
            process.stderr.write('Error: could not read file: ' + e.message + '\n');
        }
        process.exit(1);
    }

    try {
        return JSON.parse(raw);
    } catch (e) {
        process.stderr.write('Error: malformed JSON in ' + filePath + ': ' + e.message + '\n');
        process.exit(1);
    }
}

// --- Report generation ---
function generateReport(data) {
    let md = '# Weekly Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    if (data.tasks.length === 0) {
        md += '| No tasks | - | - |\n';
    } else {
        for (const item of data.tasks) {
            const name = escapeCell(item.name);
            const status = escapeCell(item.status);
            const hours = escapeCell(item.hours);
            md += '| ' + name + ' | ' + status + ' | ' + hours + ' |\n';
        }
    }

    md += '\n## Summary\n\n';
    md += '- Total tasks: ' + data.tasks.length + '\n';

    if (data.tasks.length > 0) {
        const completed = data.tasks.filter(t => t.status === 'done').length;
        md += '- Completed: ' + completed + '\n';
        md += '- Completion rate: ' + (completed / data.tasks.length * 100).toFixed(1) + '%\n';
    } else {
        md += '- Completed: 0\n';
        md += '- Completion rate: 0.0%\n';
    }

    return md;
}

// --- Main execution (wrapped in try-catch) ---
try {
    const rawData = readData(fullInputPath);

    // Input validation (Task 3)
    if (rawData === null || rawData === undefined) {
        process.stderr.write('Error: input data is empty\n');
        process.exit(1);
    }

    // Normalize input shape: bare array → {tasks: array}
    let data;
    if (Array.isArray(rawData)) {
        data = { tasks: rawData };
    } else if (rawData && typeof rawData === 'object' && Array.isArray(rawData.tasks)) {
        data = rawData;
    } else {
        process.stderr.write('Error: input data must contain a \'tasks\' array\n');
        process.exit(1);
    }

    // Recursive redaction (Task 4)
    data = redactDeep(data);

    const report = generateReport(data);

    try {
        fs.writeFileSync(outputPath, report);
    } catch (e) {
        process.stderr.write('Error: could not write report: ' + e.message + '\n');
        process.exit(1);
    }

    console.log('Report generated: ' + outputPath);
} catch (e) {
    process.stderr.write('Error: unexpected error: ' + e.message + '\n');
    process.exit(1);
}
