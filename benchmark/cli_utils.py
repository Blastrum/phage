"""
Cross-platform CLI resolution utilities for TwoPass.

On Windows, npm-installed CLIs (claude, codex) are .cmd wrappers that
Python's subprocess cannot find without shell=True or explicit .cmd suffix.
This module provides consistent CLI resolution across platforms.
"""

import platform
import shutil
import subprocess
from pathlib import Path


def resolve_cli(name: str) -> str | None:
    """
    Find the full path to a CLI tool, handling Windows .cmd wrappers.

    Returns the resolved path, or None if not found.
    """
    # Try direct resolution first
    path = shutil.which(name)
    if path:
        return path

    # On Windows, try .cmd extension
    if platform.system() == "Windows":
        path = shutil.which(f"{name}.cmd")
        if path:
            return path

    return None


def run_cli(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    """
    Run a CLI command with cross-platform compatibility.

    On Windows, uses shell=True to resolve .cmd wrappers and
    forces UTF-8 encoding to avoid cp932 decode errors.
    Passes all other kwargs to subprocess.run.
    """
    if platform.system() == "Windows":
        # On Windows, resolve the command first
        resolved = resolve_cli(args[0])
        if resolved:
            args = [resolved] + args[1:]
        # Use shell=True for .cmd wrapper compatibility
        kwargs["shell"] = True
        # Force UTF-8 to avoid cp932 decode errors on Japanese Windows
        if kwargs.get("text") or kwargs.get("encoding"):
            kwargs.setdefault("encoding", "utf-8")
            kwargs.setdefault("errors", "replace")

    return subprocess.run(args, **kwargs)


def check_cli_available(name: str) -> tuple[bool, str]:
    """
    Check if a CLI tool is available and can execute.

    Returns (available: bool, version_or_error: str).
    """
    resolved = resolve_cli(name)
    if not resolved:
        return False, f"{name} not found in PATH"

    try:
        result = subprocess.run(
            [resolved, "--version"],
            capture_output=True, text=True, timeout=10,
            shell=(platform.system() == "Windows"),
        )
        if result.returncode == 0:
            version = (result.stdout or result.stderr).strip().split("\n")[0]
            return True, version
        else:
            return False, f"{name} returned exit code {result.returncode}"
    except subprocess.TimeoutExpired:
        return False, f"{name} timed out on version check"
    except Exception as e:
        return False, str(e)
