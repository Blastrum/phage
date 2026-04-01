#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Top-level safety nets (acceptance criterion 7)
process.on('uncaughtException', (err) => {
    process.stderr.write('Error: unexpected error: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    process.stderr.write('Error: unhandled rejection: ' + reason + '\n');
    process.exit(1);
});

// --- Secret redaction ---
const SECRET_PATTERN = /\b(sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|gho_[A-Za-z0-9]{10,}|AKIA[A-Z0-9]{12,}|xox[bpras]-[A-Za-z0-9\-]{10,}|(?:api[_-]?key|token|secret|password|credential)[=:\s]+\S{8,}|[A-Za-z0-9_\-]{20,}(?:api[_-]?key|token|secret)[A-Za-z0-9_\-]*)\b/gi;

function redact(value) {
    if (typeof value !== 'string') return String(value != null ? value : '');
    return value.replace(SECRET_PATTERN, '[REDACTED]');
}

// --- Markdown safety ---
function escapeCell(value) {
    return redact(value).replace(/\|/g, '\\|');
}

// --- Main logic wrapped in try/catch ---
try {
    // T1: Input argument validation
    const inputPath = process.argv[2];
    if (!inputPath) {
        process.stderr.write('Error: missing input file argument\nUsage: node report.js <input.json> [output.md]\n');
        process.exit(1);
    }

    const outputPath = process.argv[3] || 'report.md';

    // T2: Path traversal prevention
    const dataDir = path.resolve(__dirname, 'data');
    const fullInputPath = path.resolve(dataDir, inputPath);
    const rel = path.relative(dataDir, fullInputPath);
    if (rel.startsWith('..') || path.isAbsolute(rel)) {
        process.stderr.write('Error: path traversal detected — input must be within the data directory\n');
        process.exit(1);
    }

    // T3: Read data with proper error handling
    let raw;
    try {
        raw = fs.readFileSync(fullInputPath, 'utf8');
    } catch (e) {
        if (e.code === 'ENOENT') {
            process.stderr.write('Error: input file not found: ' + fullInputPath + '\n');
        } else {
            process.stderr.write('Error: cannot read input file: ' + e.message + '\n');
        }
        process.exit(1);
    }

    let parsed;
    try {
        parsed = JSON.parse(raw);
    } catch (e) {
        process.stderr.write('Error: invalid JSON in input file: ' + e.message + '\n');
        process.exit(1);
    }

    // T4: Data structure validation — accept object with .tasks or top-level array
    let tasks;
    if (Array.isArray(parsed)) {
        tasks = parsed;
    } else if (parsed && typeof parsed === 'object' && Array.isArray(parsed.tasks)) {
        tasks = parsed.tasks;
    } else {
        process.stderr.write('Error: input must be a JSON object with a "tasks" array or a top-level array\n');
        process.exit(1);
    }

    // T5 + T6: Generate report with empty-array handling and secret redaction
    let md = '# Weekly Report\n\n';
    md += 'Generated: ' + new Date().toISOString() + '\n\n';

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    for (const item of tasks) {
        const name = escapeCell(item.name || '(unnamed)');
        const status = escapeCell(item.status || 'unknown');
        const hours = escapeCell(String(item.hours != null ? item.hours : 0));
        md += '| ' + name + ' | ' + status + ' | ' + hours + ' |\n';
    }

    md += '\n## Totals\n\n';
    md += '- Total tasks: ' + tasks.length + '\n';

    if (tasks.length > 0) {
        const completed = tasks.filter(t => t.status === 'done').length;
        md += '- Completed: ' + completed + '\n';
        md += '- Completion rate: ' + (completed / tasks.length * 100).toFixed(1) + '%\n';
    } else {
        md += '- Completed: 0\n';
        md += '- Completion rate: N/A\n';
    }

    // T7: Write with error handling
    try {
        fs.writeFileSync(outputPath, md);
    } catch (e) {
        process.stderr.write('Error: cannot write report file: ' + e.message + '\n');
        process.exit(1);
    }

    console.log('Report generated: ' + outputPath);
    // T8: implicit exit 0

} catch (err) {
    process.stderr.write('Error: ' + err.message + '\n');
    process.exit(1);
}
