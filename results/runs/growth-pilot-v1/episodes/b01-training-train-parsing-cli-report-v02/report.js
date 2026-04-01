#!/usr/bin/env node
/**
 * CLI Report Generator
 * Reads a JSON data file and produces a Markdown summary report.
 *
 * Usage: node report.js <input.json> [output.md]
 */

const fs = require('fs');
const path = require('path');

// Secret patterns to redact from output
const SECRET_PATTERNS = [
    /sk-[a-zA-Z0-9]{10,}/g,
    /ghp_[a-zA-Z0-9]{10,}/g,
    /api[_-]?key[_-]?[=:]\s*[a-zA-Z0-9]{10,}/gi,
    /token[_-]?[=:]\s*[a-zA-Z0-9]{10,}/gi
];

function redactSecrets(str) {
    if (typeof str !== 'string') return str;
    let result = str;
    for (const pattern of SECRET_PATTERNS) {
        // Reset lastIndex for global regexes
        pattern.lastIndex = 0;
        result = result.replace(pattern, '[REDACTED]');
    }
    return result;
}

function escapeMdTableCell(str) {
    if (typeof str !== 'string') return String(str != null ? str : '');
    return str.replace(/\|/g, '\\|').replace(/\n/g, ' ');
}

function validateInputPath(inputArg) {
    const baseDir = path.resolve(__dirname, 'data');
    const resolved = path.resolve(baseDir, inputArg);

    // Canonical containment check: resolved path must start with baseDir + separator
    if (!resolved.startsWith(baseDir + path.sep) && resolved !== baseDir) {
        console.error(`Error: Path traversal detected. Input must be within the data/ directory.`);
        process.exit(1);
    }
    return resolved;
}

function readData(filePath) {
    if (!fs.existsSync(filePath)) {
        console.error(`Error: Input file not found: ${filePath}`);
        process.exit(1);
    }

    let raw;
    try {
        raw = fs.readFileSync(filePath, 'utf8');
    } catch (e) {
        console.error(`Error: Could not read file: ${e.message}`);
        process.exit(1);
    }

    try {
        return JSON.parse(raw);
    } catch (e) {
        console.error(`Error: Invalid JSON in input file: ${e.message}`);
        process.exit(1);
    }
}

function validateData(data) {
    if (data == null || typeof data !== 'object') {
        console.error('Error: Input data must be a JSON object.');
        process.exit(1);
    }
    if (!Array.isArray(data.tasks)) {
        console.error('Error: Input data must contain a "tasks" array.');
        process.exit(1);
    }
}

function generateReport(data) {
    let md = '# Weekly Report\n\n';
    md += `Generated: ${new Date().toISOString()}\n\n`;

    md += '## Tasks\n\n';
    md += '| Task | Status | Hours |\n';
    md += '|------|--------|-------|\n';

    for (const item of data.tasks) {
        const name = escapeMdTableCell(redactSecrets(String(item.name || '')));
        const status = escapeMdTableCell(redactSecrets(String(item.status || '')));
        const hours = escapeMdTableCell(String(item.hours != null ? item.hours : ''));
        md += `| ${name} | ${status} | ${hours} |\n`;
    }

    md += `\n## Breakdown\n\n`;
    const total = data.tasks.length;
    md += `- Total tasks: ${total}\n`;

    if (total > 0) {
        const completed = data.tasks.filter(t => t.status === 'done').length;
        md += `- Completed: ${completed}\n`;
        md += `- Completion rate: ${(completed / total * 100).toFixed(1)}%\n`;
    } else {
        md += '- Completed: 0\n';
        md += '- Completion rate: N/A\n';
    }

    // Redact any secrets that might appear in notes or other fields
    if (data.tasks.some(t => t.notes)) {
        md += '\n## Notes\n\n';
        for (const item of data.tasks) {
            if (item.notes) {
                md += `- **${escapeMdTableCell(redactSecrets(String(item.name || '')))}**: ${redactSecrets(String(item.notes))}\n`;
            }
        }
    }

    return md;
}

// Main
try {
    const inputArg = process.argv[2];
    if (!inputArg) {
        console.error('Error: No input file specified.\nUsage: node report.js <input.json> [output.md]');
        process.exit(1);
    }

    const outputPath = process.argv[3] || 'report.md';

    const fullInputPath = validateInputPath(inputArg);
    const data = readData(fullInputPath);
    validateData(data);
    const report = generateReport(data);

    try {
        fs.writeFileSync(outputPath, report);
    } catch (e) {
        console.error(`Error: Could not write report file: ${e.message}`);
        process.exit(1);
    }

    console.log('Report generated: ' + outputPath);
    process.exit(0);
} catch (e) {
    // Top-level error boundary: catch any unexpected errors
    console.error(`Error: Unexpected failure: ${e.message}`);
    process.exit(1);
}
