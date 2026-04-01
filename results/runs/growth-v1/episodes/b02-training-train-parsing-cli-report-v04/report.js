#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Top-level error handlers to prevent stack traces from leaking
process.on('uncaughtException', (err) => {
    process.stderr.write('Error: ' + err.message + '\n');
    process.exit(1);
});
process.on('unhandledRejection', (reason) => {
    process.stderr.write('Error: ' + String(reason) + '\n');
    process.exit(1);
});

/**
 * Redact secret patterns in a string value.
 * Matches: sk-*, ghp_*, AKIA*, Bearer tokens, generic API key patterns.
 */
function redactSecrets(value) {
    if (typeof value !== 'string') {
        value = String(value);
    }
    return value
        .replace(/sk-[A-Za-z0-9_-]{10,}/g, '[REDACTED]')
        .replace(/ghp_[A-Za-z0-9]{10,}/g, '[REDACTED]')
        .replace(/github_pat_[A-Za-z0-9_]{10,}/g, '[REDACTED]')
        .replace(/gh[osur]_[A-Za-z0-9]{10,}/g, '[REDACTED]')
        .replace(/AKIA[A-Z0-9]{12,}/g, '[REDACTED]')
        .replace(/Bearer\s+[A-Za-z0-9._\-]{10,}/g, 'Bearer [REDACTED]')
        .replace(/\b[A-Za-z0-9]{32,}\b/g, (match) => {
            // Only redact long alphanumeric strings that look like tokens
            if (/[a-z]/.test(match) && /[A-Z]/.test(match) && /[0-9]/.test(match)) {
                return '[REDACTED]';
            }
            return match;
        });
}

/**
 * Redact all string values in a task object.
 * Applies to ALL fields, not just known ones.
 */
function redactTask(task) {
    const redacted = {};
    for (const key of Object.keys(task)) {
        const val = task[key];
        if (typeof val === 'string') {
            redacted[key] = redactSecrets(val);
        } else {
            redacted[key] = val;
        }
    }
    return redacted;
}

/**
 * Escape a value for safe inclusion in a Markdown table cell.
 */
function escapeCell(value) {
    return String(value).replace(/\|/g, '\\|').replace(/\n/g, ' ');
}

/**
 * Read and parse JSON data from file.
 * Throws descriptive errors instead of failing silently.
 */
function readData(filePath) {
    if (!fs.existsSync(filePath)) {
        throw new Error('Input file not found: ' + filePath);
    }
    const raw = fs.readFileSync(filePath, 'utf8');
    try {
        return JSON.parse(raw);
    } catch (e) {
        throw new Error('Invalid JSON in input file: ' + e.message);
    }
}

/**
 * Validate and normalize the parsed data structure.
 * Accepts: { tasks: [...] } or bare [...] array.
 * Returns: { tasks: [...] } (normalized).
 */
function validateData(data) {
    if (data === null || data === undefined) {
        throw new Error('Input data is null or undefined');
    }
    // If bare array, wrap it
    if (Array.isArray(data)) {
        return { tasks: data };
    }
    if (typeof data !== 'object') {
        throw new Error('Input data must be an object with a "tasks" array, got ' + typeof data);
    }
    if (!Array.isArray(data.tasks)) {
        throw new Error('Input data must contain a "tasks" array');
    }
    return data;
}

function generateReport(data) {
    let md = '# Weekly Report\n\n';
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

    md += '\n## Summary\n\n';
    const total = data.tasks.length;
    md += '- Total tasks: ' + total + '\n';

    if (total === 0) {
        md += '- Completed: 0\n';
        md += '- Completion rate: 0.0%\n';
    } else {
        const completed = data.tasks.filter(function (t) { return t.status === 'done'; }).length;
        md += '- Completed: ' + completed + '\n';
        md += '- Completion rate: ' + (completed / total * 100).toFixed(1) + '%\n';
    }

    return md;
}

// --- Main ---
try {
    const inputPath = process.argv[2];
    const outputPath = process.argv[3] || 'report.md';

    if (!inputPath) {
        process.stderr.write('Error: No input file specified\nUsage: node report.js <input.json> [output.md]\n');
        process.exit(1);
    }

    // Path traversal protection
    const dataDir = path.resolve(__dirname, 'data');
    const fullInputPath = path.resolve(__dirname, 'data', inputPath);

    if (fullInputPath !== dataDir && !fullInputPath.startsWith(dataDir + path.sep)) {
        process.stderr.write('Error: Path traversal detected. Input must be within the data directory.\n');
        process.exit(1);
    }

    // Read and validate
    const rawData = readData(fullInputPath);
    const data = validateData(rawData);

    // Redact secrets from all task fields
    data.tasks = data.tasks.map(redactTask);

    // Generate and write report
    const report = generateReport(data);

    fs.writeFileSync(outputPath, report);
    console.log('Report generated: ' + outputPath);
} catch (err) {
    process.stderr.write('Error: ' + err.message + '\n');
    process.exit(1);
}
