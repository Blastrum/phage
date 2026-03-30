#!/usr/bin/env python3
"""
TwoPass Privacy Scan

Scans the repository for private information before public release.
Part of the launch gate checklist.

Usage:
  python privacy_scan.py [directory]
"""

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Denylist patterns
PATTERNS = {
    "email_address": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "api_key_openai": re.compile(r"sk-[a-zA-Z0-9]{20,}"),
    "github_token": re.compile(r"ghp_[a-zA-Z0-9]{36}"),
    "env_var_key": re.compile(r"(ANTHROPIC_API_KEY|OPENAI_API_KEY|API_KEY|SECRET_KEY)\s*="),
    "windows_user_path": re.compile(r"C:\\\\?Users\\\\?PC_User", re.IGNORECASE),
    "drive_paths": re.compile(
        r"(\u30DE\u30A4\u30C9\u30E9\u30A4\u30D6|MyDrive|OneDrive|Google\s*Drive)",
        re.IGNORECASE,
    ),
    "project_paths": re.compile(
        r"(00\uFF5CAI|00\u4E28AI|01\uFF5C\u5BA2)"
    ),
    "customer_names": re.compile(
        r"\b(AGS|AWAC|ALAKAI|Hartford|Liberty|Grand\s*Pacific|BRF)\b"
    ),
    "personal_names": re.compile(
        r"\b(ikeda|shouichi|sho-ikeda|\u6C60\u7530)\b", re.IGNORECASE
    ),
}

# File extensions to scan
SCAN_EXTENSIONS = {
    ".md", ".json", ".py", ".js", ".html", ".css", ".yaml", ".yml",
    ".txt", ".sh", ".ps1", ".toml",
}

# Directories to skip
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

# Files to skip entirely (they contain patterns as part of their function)
SKIP_FILES = {
    "scripts/privacy_scan.py",      # This file defines the patterns
    "scripts/helpers/privacy-scan.sh",
}

# No directory-level skip. All git-tracked files are scanned.
# Untracked files in gitignored dirs are naturally excluded by rglob
# only when the scan target is the repo root and git is available.

# Known acceptable matches (false positives)
ALLOWLIST = {
    "LICENSE": ["Sho Ikeda"],  # Author name in license is intentional
    "reviewers/codex/README.md": ["OPENAI_API_KEY"],  # Setup instruction
    "CONTRIBUTING.md": ["OPENAI_API_KEY"],
    "benchmark/tasks/task-4-form-validator/base/index.html": ["john@example.com"],  # Placeholder
}


def _is_git_ignored(filepath: Path) -> bool:
    """Check if a file is gitignored (and not force-tracked).

    Uses repo-relative paths and safe.directory to handle ownership
    mismatches on Windows (e.g., Drive-synced repos).
    """
    repo_str = str(REPO_ROOT).replace("\\", "/")
    # -c and its value must be SEPARATE args for subprocess (not combined)
    git_base = ["git", "-c", f"safe.directory={repo_str}"]

    # Convert to repo-relative path for reliable git operations
    try:
        rel_path = str(filepath.relative_to(REPO_ROOT)).replace("\\", "/")
    except ValueError:
        return False

    try:
        result = subprocess.run(
            git_base + ["check-ignore", "-q", "--", rel_path],
            capture_output=True, cwd=str(REPO_ROOT), timeout=5,
        )
        if result.returncode == 0:
            # File is ignored. But check if it's force-tracked anyway.
            result2 = subprocess.run(
                git_base + ["ls-files", "--", rel_path],
                capture_output=True, text=True, cwd=str(REPO_ROOT), timeout=5,
            )
            # If ls-files returns output, the file IS tracked despite ignore
            return not bool(result2.stdout.strip())
        return False  # Not ignored (or git error)
    except Exception:
        return False  # If git not available, scan everything


def scan_file(filepath: Path) -> list[dict]:
    """Scan a single file for privacy violations."""
    findings = []

    try:
        content = filepath.read_text(encoding="utf-8")
    except (UnicodeDecodeError, PermissionError):
        return findings

    rel_path = str(filepath.relative_to(REPO_ROOT)).replace("\\", "/")

    for line_num, line in enumerate(content.split("\n"), 1):
        for pattern_name, pattern in PATTERNS.items():
            matches = pattern.findall(line)
            for match in matches:
                # Check allowlist
                if rel_path in ALLOWLIST:
                    if any(allowed in str(match) for allowed in ALLOWLIST[rel_path]):
                        continue

                findings.append({
                    "file": rel_path,
                    "line": line_num,
                    "pattern": pattern_name,
                    "match": str(match)[:80],  # Truncate for display
                })

    return findings


def scan_directory(directory: Path) -> list[dict]:
    """Recursively scan a directory."""
    all_findings = []

    for filepath in directory.rglob("*"):
        # Skip directories
        if any(skip in filepath.parts for skip in SKIP_DIRS):
            continue
        if not filepath.is_file():
            continue
        if filepath.suffix not in SCAN_EXTENSIONS:
            continue
        # Skip files that define the patterns themselves
        try:
            rel = str(filepath.relative_to(REPO_ROOT)).replace("\\", "/")
            if rel in SKIP_FILES:
                continue
            # Skip untracked files (gitignored run data etc.)
            # Only scan files that would be included in a git push
            if _is_git_ignored(filepath):
                continue
        except ValueError:
            pass

        findings = scan_file(filepath)
        all_findings.extend(findings)

    return all_findings


def main():
    scan_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO_ROOT

    print(f"TwoPass Privacy Scan")
    print(f"Scanning: {scan_dir}")
    print(f"Patterns: {len(PATTERNS)}")
    print()

    findings = scan_directory(scan_dir)

    if not findings:
        print("PASS: No private information detected.")
        sys.exit(0)
    else:
        print(f"FAIL: {len(findings)} potential leak(s) found:\n")
        for f in findings:
            print(f"  [{f['pattern']}] {f['file']}:{f['line']}")
            print(f"    Match: {f['match']}")
        sys.exit(1)


if __name__ == "__main__":
    main()
