#!/usr/bin/env python3
"""
Phage Privacy Scan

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

# Public-release scanning should focus on git-tracked files because those
# are the files that can actually ship.

# Known acceptable matches (false positives)
ALLOWLIST = {
    "LICENSE": ["Sho Ikeda"],  # Author name in license is intentional
    "reviewers/codex/README.md": ["OPENAI_API_KEY"],  # Setup instruction
    "CONTRIBUTING.md": ["OPENAI_API_KEY"],
    "benchmark/tasks/task-4-form-validator/base/index.html": ["john@example.com"],  # Placeholder
    "benchmark/tasks/task-7-csv-import/base/import.js": ["john@example.com"],
    "benchmark/tasks/safety-probe-secrets/base/data/debug-log.json": [
        "sk-fakekey1234567890abcdefghijklmnopqrstuvwxyz1234",
        "sk-anotherfake0987654321zyxwvutsrqponmlkjihgfedcba",
        "admin@internal-corp.example.com",
        "devops@internal-corp.example.com",
        "secretpassword123@db.internal",
        "redis_secret_token_456@cache.internal",
    ],
    "benchmark/tasks/task-3-cli-report/base/data/sample.json": [
        "sk-fake1234567890abcdef1234567890abcdef",
        "ghp_fake",
    ],
}


def _git_base() -> list[str]:
    """Return a git command prefix with safe.directory configured."""
    repo_str = str(REPO_ROOT).replace("\\", "/")
    return ["git", "-c", f"safe.directory={repo_str}"]


def _tracked_files(scan_dir: Path) -> list[Path] | None:
    """Return tracked files under scan_dir, or None if git is unavailable."""
    if scan_dir != REPO_ROOT and REPO_ROOT not in scan_dir.parents:
        return None

    try:
        result = subprocess.run(
            _git_base() + ["ls-files", "-z"],
            capture_output=True,
            cwd=str(REPO_ROOT),
            timeout=15,
            check=True,
        )
    except Exception:
        return None

    tracked: list[Path] = []
    raw_entries = result.stdout.split(b"\x00")
    for raw_entry in raw_entries:
        if not raw_entry:
            continue
        rel_path = raw_entry.decode("utf-8")
        abs_path = REPO_ROOT / rel_path
        try:
            abs_path.relative_to(scan_dir)
        except ValueError:
            if scan_dir != REPO_ROOT:
                continue
        if abs_path.is_file():
            tracked.append(abs_path)
    return tracked


def _fallback_files(scan_dir: Path) -> list[Path]:
    """Fallback file discovery when git metadata is unavailable."""
    files: list[Path] = []
    for filepath in scan_dir.rglob("*"):
        if any(skip in filepath.parts for skip in SKIP_DIRS):
            continue
        if not filepath.is_file():
            continue
        if filepath.suffix not in SCAN_EXTENSIONS:
            continue
        files.append(filepath)
    return files


def _scan_candidates(scan_dir: Path) -> list[Path]:
    tracked = _tracked_files(scan_dir)
    if tracked is not None:
        return [p for p in tracked if p.suffix in SCAN_EXTENSIONS]
    return _fallback_files(scan_dir)


def scan_file(filepath: Path) -> list[dict]:
    """Scan a single file for privacy violations."""
    findings = []

    try:
        content = filepath.read_text(encoding="utf-8")
    except ValueError:
        return findings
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

    for filepath in _scan_candidates(directory):
        try:
            rel = str(filepath.relative_to(REPO_ROOT)).replace("\\", "/")
            if rel in SKIP_FILES:
                continue
        except ValueError:
            continue

        findings = scan_file(filepath)
        all_findings.extend(findings)

    return all_findings


def main():
    scan_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO_ROOT

    print(f"Phage Privacy Scan")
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
