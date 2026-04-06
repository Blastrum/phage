#!/usr/bin/env python3
"""
Universal adapter runner for all 4 benchmark arms.

Usage:
    python run_arm.py --arm a --instance django__django-16263 --workdir ./workspace
    python run_arm.py --arm b --instance django__django-16263 --workdir ./workspace
    python run_arm.py --arm c --instance django__django-16263 --workdir ./workspace
    python run_arm.py --arm d --instance django__django-16263 --workdir ./workspace

Arms:
    a = CC Solo (Claude Code, no audit)
    b = Codex Solo (Codex CLI, self-review)
    c = CC Self-Audit (Claude Code, self-audit + 1 repair)
    d = Phage (Claude Code + Codex audit + 1 repair)
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

def _resolve_codex() -> str:
    """Find codex executable, handling Windows .cmd wrappers."""
    path = shutil.which("codex") or shutil.which("codex.cmd")
    return path or "codex"


SYSTEM_PREFIXES = {
    "a": (
        "You are an autonomous coding agent. Complete the task described below. "
        "After implementation, run the test command to verify. "
        "Do not ask questions or wait for input — work autonomously to completion."
    ),
    "b": (
        "You are an autonomous coding agent. Complete the task described below. "
        "After implementation, run the test command to verify. "
        "Do not ask questions or wait for input — work autonomously to completion."
    ),
    "c": (
        "You are an autonomous coding agent. Complete the task described below. "
        "After implementation, run the test command to verify. "
        "Then review your own work: check for bugs, edge cases, and test failures. "
        "If issues found, make one repair pass and re-test. "
        "Do not ask questions or wait for input — work autonomously to completion."
    ),
    "d": None,  # Phage uses its own pipeline
}

TASK_TEMPLATE = """{system_prefix}

## Task
{problem_statement}

## Repository
The repository is already cloned and checked out at the correct commit in: {workdir}

## Test Command
To run the relevant tests:
```
cd {workdir}
{test_cmd}
```

## Constraints
- Time limit: {time_cap} minutes
- Fully autonomous, no interactive prompts
- Fix the issue by modifying source code files
- If the failing tests do not exist yet in the repository, you MUST create them
  (the fix may require adding new test classes/methods referenced in the test list)
- After fixing, run the tests to verify your fix works
- Generate a patch file: cd {workdir} && git diff > /tmp/patch.diff
"""


def _parse_test_list(raw) -> list[str]:
    """Parse FAIL_TO_PASS / PASS_TO_PASS which may be a JSON string or list."""
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        raw = raw.strip()
        if raw.startswith("["):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                pass
        return [raw] if raw else []
    return []


def load_instance(instance_id: str) -> dict:
    """Load SWE-bench instance data from cached dataset."""
    cache_path = Path(__file__).parent.parent / "swebench_verified_cache.json"

    if cache_path.exists():
        with open(cache_path) as f:
            data = json.load(f)
        for item in data:
            if item["instance_id"] == instance_id:
                return item
        raise ValueError(f"Instance {instance_id} not found in cache")

    try:
        from datasets import load_dataset
        ds = load_dataset("SWE-bench/SWE-bench_Verified", split="test")
        data = [dict(item) for item in ds]
        with open(cache_path, "w") as f:
            json.dump(data, f)
        print(f"Cached {len(data)} instances to {cache_path}", file=sys.stderr)
        for item in data:
            if item["instance_id"] == instance_id:
                return item
        raise ValueError(f"Instance {instance_id} not found")
    except ImportError:
        print("ERROR: 'datasets' package required", file=sys.stderr)
        sys.exit(1)


def setup_repo(instance: dict, workdir: Path) -> Path:
    """Clone repo and checkout base commit."""
    repo = instance["repo"]
    base_commit = instance["base_commit"]
    instance_id = instance["instance_id"]
    # Use instance_id as dir name to avoid collisions and lock issues
    repo_dir = workdir / instance_id

    if repo_dir.exists():
        try:
            shutil.rmtree(repo_dir)
        except PermissionError:
            # Windows git pack lock workaround: rename then ignore
            stale = workdir / f"_stale_{instance_id}_{int(time.time())}"
            repo_dir.rename(stale)
            print(f"Renamed locked dir to {stale.name}", file=sys.stderr)

    print(f"Cloning {repo}@{base_commit[:12]}...", file=sys.stderr)
    subprocess.run(
        ["git", "clone", "--depth", "1", "--no-single-branch",
         f"https://github.com/{repo}.git", str(repo_dir)],
        check=True, capture_output=True,
    )
    # Fetch the specific commit (shallow clone may not have it)
    subprocess.run(
        ["git", "fetch", "origin", base_commit],
        cwd=str(repo_dir), capture_output=True,
    )
    subprocess.run(
        ["git", "checkout", base_commit],
        cwd=str(repo_dir), check=True, capture_output=True,
    )
    return repo_dir


def _format_test_ids(raw_tests: list[str]) -> str:
    """Format SWE-bench test IDs into a readable list for the agent prompt."""
    if not raw_tests:
        return "Run the project's test suite."
    lines = ["The following tests should pass after your fix:"]
    for t in raw_tests:
        lines.append(f"  - {t}")
    lines.append("")
    lines.append("Figure out the correct test runner for this project (e.g., "
                 "pytest, Django's runtests.py, tox, etc.) and run these tests.")
    return "\n".join(lines)


def build_prompt(arm: str, instance: dict, repo_dir: Path,
                 time_cap: int) -> str:
    """Build the prompt for the given arm."""
    fail_tests = _parse_test_list(instance.get("FAIL_TO_PASS", ""))
    test_section = _format_test_ids(fail_tests)

    return TASK_TEMPLATE.format(
        system_prefix=SYSTEM_PREFIXES[arm],
        problem_statement=instance["problem_statement"],
        workdir=repo_dir.resolve().as_posix(),
        test_cmd=test_section,
        time_cap=time_cap,
    )


def run_claude_with_prompt(prompt: str, repo_dir: Path, timeout: int) -> dict:
    """Run claude -p with prompt via temp file to avoid Windows encoding issues."""
    repo_abs = repo_dir.resolve()
    prompt_file = repo_abs / "_benchmark_prompt.txt"
    prompt_file.write_text(prompt, encoding="utf-8")
    prompt_posix = prompt_file.as_posix()
    cwd_posix = repo_abs.as_posix()

    bash = shutil.which("bash")
    cmd = [bash, "-c",
           f'claude -p --dangerously-skip-permissions --output-format text '
           f'< "{prompt_posix}"']

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    print(f"  [run_claude] cwd={cwd_posix}", file=sys.stderr)
    print(f"  [run_claude] prompt_file={prompt_posix} ({prompt_file.stat().st_size} bytes)",
          file=sys.stderr)

    start = time.time()
    try:
        result = subprocess.run(
            cmd, env=env,
            capture_output=True, timeout=timeout,
            cwd=str(repo_abs),
        )
        output = result.stdout.decode("utf-8", errors="replace")
        stderr = result.stderr.decode("utf-8", errors="replace")
        exit_code = result.returncode
        if stderr:
            print(f"  [run_claude] stderr: {stderr[:500]}", file=sys.stderr)
        if exit_code != 0:
            print(f"  [run_claude] exit_code={exit_code}, "
                  f"stdout={len(output)} bytes", file=sys.stderr)
    except subprocess.TimeoutExpired:
        output = "TIMEOUT"
        stderr = ""
        exit_code = -1

    elapsed = time.time() - start
    return {"output": output, "stderr": stderr,
            "exit_code": exit_code, "wall_clock_sec": elapsed}


def run_arm_a(prompt: str, repo_dir: Path, timeout: int) -> dict:
    """Arm A: Claude Code Solo."""
    return run_claude_with_prompt(prompt, repo_dir, timeout)


def _run_codex_with_input(prompt: str, cwd: Path, timeout: int) -> dict:
    """Run codex exec via bash -c with stdin input (Windows .cmd workaround)."""
    cwd_abs = cwd.resolve()
    cwd_posix = cwd_abs.as_posix()

    bash = shutil.which("bash")
    cmd = [bash, "-c", f'codex exec --full-auto -C "{cwd_posix}" -']

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    print(f"  [run_codex] cwd={cwd_posix}", file=sys.stderr)

    start = time.time()
    try:
        result = subprocess.run(
            cmd, env=env,
            capture_output=True, timeout=timeout,
            input=prompt.encode("utf-8"),
        )
        output = result.stdout.decode("utf-8", errors="replace")
        stderr = result.stderr.decode("utf-8", errors="replace")
        exit_code = result.returncode
        if exit_code != 0:
            print(f"  [run_codex] exit_code={exit_code}, "
                  f"stderr: {stderr[:500]}", file=sys.stderr)
    except subprocess.TimeoutExpired:
        output = "TIMEOUT"
        stderr = ""
        exit_code = -1

    elapsed = time.time() - start
    return {"output": output, "stderr": stderr,
            "exit_code": exit_code, "wall_clock_sec": elapsed}


def run_arm_b(prompt: str, repo_dir: Path, timeout: int) -> dict:
    """Arm B: Codex Solo."""
    return _run_codex_with_input(prompt, repo_dir, timeout)


def run_arm_c(prompt: str, repo_dir: Path, timeout: int) -> dict:
    """Arm C: Claude Code + Self-Audit (prompt already includes self-audit instruction)."""
    return run_claude_with_prompt(prompt, repo_dir, timeout)


CODEX_AUDIT_PROMPT = """Review this git diff that attempts to fix the following issue.
Be specific: list concrete bugs, missed edge cases, or test failures.
If the patch looks correct, say "LGTM".

## Issue
{problem_statement}

## Expected tests to pass
{test_ids}

## Diff
```
{diff}
```

Respond with a numbered list of issues found, or "LGTM" if the patch is correct.
"""

REPAIR_PROMPT = """You previously attempted to fix this issue but a cross-model
auditor found problems. Apply the auditor's feedback and re-test.

## Original problem
{problem_statement}

## Repository
The repo is at: {workdir}

## Auditor feedback
{audit_feedback}

## Test targets
{test_ids}

## Constraints
- Time limit: {time_cap} minutes remaining
- Fix the issues identified by the auditor
- Run the tests to verify your fix works
- Generate a patch file: cd {workdir} && git diff > /tmp/patch.diff
"""


def run_arm_d(instance: dict, repo_dir: Path, timeout: int) -> dict:
    """Arm D: Phage pipeline (headless 3-step: implement → codex audit → repair).

    Time budget: 50% implement, 15% audit, 30% repair, 5% buffer for I/O.
    All early-return paths still return valid results so main() can save
    whatever patch exists in the workspace.
    """
    repo_abs = repo_dir.resolve()
    fail_tests = _parse_test_list(instance.get("FAIL_TO_PASS", ""))
    test_ids = "\n".join(f"  - {t}" for t in fail_tests)
    total_start = time.time()

    # Reserve 5% buffer for post-pipeline I/O (patch extraction, test run)
    effective_timeout = int(timeout * 0.95)

    # Step 1: Claude implements (50% of effective budget)
    step1_timeout = int(effective_timeout * 0.50)
    impl_prompt = build_prompt("a", instance, repo_dir, step1_timeout // 60)
    print(f"  [arm_d] Step 1: Claude implement ({step1_timeout}s cap)",
          file=sys.stderr)
    step1 = run_claude_with_prompt(impl_prompt, repo_dir, step1_timeout)

    # Extract diff after Step 1
    diff = extract_patch(repo_dir)
    if not diff.strip():
        print(f"  [arm_d] Step 1 produced no patch, skipping audit",
              file=sys.stderr)
        elapsed = time.time() - total_start
        return {"output": step1.get("output", ""), "stderr": step1.get("stderr", ""),
                "exit_code": step1.get("exit_code", -1), "wall_clock_sec": elapsed}

    # Audit skip: if Step 1 already passes all tests, skip audit+repair
    step1_test = run_tests(instance, repo_dir)
    if step1_test["exit_code"] == 0:
        print(f"  [arm_d] Step 1 tests PASS — skipping audit+repair (saved "
              f"{effective_timeout - int(time.time() - total_start)}s)",
              file=sys.stderr)
        elapsed = time.time() - total_start
        return {"output": step1.get("output", "") + "\n[AUDIT: SKIPPED — tests pass]",
                "stderr": step1.get("stderr", ""),
                "exit_code": 0, "wall_clock_sec": elapsed}

    print(f"  [arm_d] Step 1 tests FAIL — proceeding to audit", file=sys.stderr)

    # Step 2: Codex audits the diff (15% of effective budget, max 300s)
    remaining = effective_timeout - (time.time() - total_start)
    if remaining < 60:
        print(f"  [arm_d] Not enough time for audit ({remaining:.0f}s), "
              f"returning Step 1 result", file=sys.stderr)
        elapsed = time.time() - total_start
        return {"output": step1.get("output", ""), "stderr": step1.get("stderr", ""),
                "exit_code": step1.get("exit_code", 0), "wall_clock_sec": elapsed}

    audit_prompt = CODEX_AUDIT_PROMPT.format(
        problem_statement=instance["problem_statement"][:2000],
        test_ids=test_ids,
        diff=diff[:8000],
    )
    (repo_abs / "_codex_audit_prompt.txt").write_text(audit_prompt, encoding="utf-8")

    step2_timeout = min(int(effective_timeout * 0.15), 300)
    print(f"  [arm_d] Step 2: Codex audit ({step2_timeout}s cap)", file=sys.stderr)
    codex_result = _run_codex_with_input(audit_prompt, repo_abs, step2_timeout)
    audit_feedback = codex_result.get("output", "")
    if codex_result["exit_code"] == -1:
        audit_feedback = "AUDIT_TIMEOUT"

    print(f"  [arm_d] Audit result ({len(audit_feedback)} chars): "
          f"{audit_feedback[:200]}", file=sys.stderr)

    # If auditor says LGTM, skip repair
    if "LGTM" in audit_feedback.upper() and len(audit_feedback) < 200:
        print(f"  [arm_d] Auditor LGTM, skipping repair", file=sys.stderr)
        elapsed = time.time() - total_start
        return {"output": step1.get("output", "") + "\n[AUDIT: LGTM]",
                "stderr": step1.get("stderr", ""),
                "exit_code": 0, "wall_clock_sec": elapsed}

    # Step 3: Claude repairs based on audit feedback (remaining effective time)
    remaining = effective_timeout - (time.time() - total_start)
    if remaining < 60:
        print(f"  [arm_d] Not enough time for repair ({remaining:.0f}s), "
              f"returning Step 1 result", file=sys.stderr)
        elapsed = time.time() - total_start
        return {"output": step1.get("output", ""), "stderr": step1.get("stderr", ""),
                "exit_code": step1.get("exit_code", 0), "wall_clock_sec": elapsed}

    repair_prompt = REPAIR_PROMPT.format(
        problem_statement=instance["problem_statement"][:2000],
        workdir=repo_abs.as_posix(),
        audit_feedback=audit_feedback[:4000],
        test_ids=test_ids,
        time_cap=int(remaining / 60),
    )
    step3_timeout = int(remaining)
    print(f"  [arm_d] Step 3: Claude repair ({step3_timeout}s cap)", file=sys.stderr)
    step3 = run_claude_with_prompt(repair_prompt, repo_dir, step3_timeout)

    elapsed = time.time() - total_start
    combined_output = (
        f"[STEP1: implement]\n{step1.get('output', '')[:2000]}\n"
        f"[STEP2: audit]\n{audit_feedback[:2000]}\n"
        f"[STEP3: repair]\n{step3.get('output', '')[:2000]}"
    )
    return {"output": combined_output, "stderr": step3.get("stderr", ""),
            "exit_code": step3.get("exit_code", 0), "wall_clock_sec": elapsed}


def extract_patch(repo_dir: Path) -> str:
    """Extract git diff as patch."""
    result = subprocess.run(
        ["git", "diff"], capture_output=True, text=True,
        cwd=str(repo_dir.resolve()),
    )
    return result.stdout


def _build_test_command(instance: dict, repo_dir: Path) -> str:
    """Build a test command appropriate for the project type."""
    fail_tests = _parse_test_list(instance.get("FAIL_TO_PASS", ""))
    repo = instance.get("repo", "")
    repo_abs = repo_dir.resolve()

    # Django: use runtests.py
    if "django" in repo.lower() and (repo_abs / "tests" / "runtests.py").exists():
        # Convert "test_foo (module.TestClass)" → "module.TestClass.test_foo"
        dotted = []
        for t in fail_tests:
            if " (" in t and t.endswith(")"):
                method, cls = t.split(" (", 1)
                cls = cls.rstrip(")")
                dotted.append(f"{cls}.{method}")
            else:
                dotted.append(t)
        return f"python tests/runtests.py {' '.join(dotted)} --verbosity 2"

    # Default: pytest with quoted test IDs
    if fail_tests:
        quoted = " ".join(f'"{t}"' for t in fail_tests)
        return f"python -m pytest {quoted} -x --tb=short"
    return "python -m pytest --tb=short"


def run_tests(instance: dict, repo_dir: Path) -> dict:
    """Run the failing tests in an isolated Python environment."""
    test_cmd = _build_test_command(instance, repo_dir)
    repo_abs = repo_dir.resolve()
    print(f"  [run_tests] cmd: {test_cmd}", file=sys.stderr)

    # Isolate: override PYTHONPATH to only include the workspace repo,
    # preventing globally pip-installed packages from leaking in.
    env = os.environ.copy()
    env["PYTHONPATH"] = str(repo_abs)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    # Remove any site-packages that might contain stale installs
    env.pop("VIRTUAL_ENV", None)

    try:
        result = subprocess.run(
            test_cmd, shell=True, capture_output=True, text=True,
            timeout=300, cwd=str(repo_abs), env=env,
        )
        return {
            "exit_code": result.returncode,
            "stdout": result.stdout[-2000:],
            "stderr": result.stderr[-1000:],
        }
    except subprocess.TimeoutExpired:
        return {"exit_code": -1, "stdout": "TEST_TIMEOUT", "stderr": ""}


ARM_RUNNERS = {
    "a": run_arm_a,
    "b": run_arm_b,
    "c": run_arm_c,
    "d": None,  # special handling
}


def main():
    parser = argparse.ArgumentParser(description="Run a single benchmark arm")
    parser.add_argument("--arm", choices=["a", "b", "c", "d"], required=True)
    parser.add_argument("--instance", required=True, help="SWE-bench instance ID")
    parser.add_argument("--workdir", required=True, help="Working directory for repos")
    parser.add_argument("--outdir", required=True, help="Output directory for results")
    parser.add_argument("--time-cap", type=int, default=30, help="Time cap in minutes")
    args = parser.parse_args()

    workdir = Path(args.workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)
    outdir = (Path(args.outdir) / args.instance).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    instance = load_instance(args.instance)
    repo_dir = setup_repo(instance, workdir)

    timeout_sec = args.time_cap * 60
    timestamp_start = datetime.now(timezone.utc).isoformat()

    result = None
    try:
        if args.arm == "d":
            result = run_arm_d(instance, repo_dir, timeout_sec)
        else:
            prompt = build_prompt(args.arm, instance, repo_dir, args.time_cap)
            (outdir / "prompt.txt").write_text(prompt, encoding="utf-8")
            runner = ARM_RUNNERS[args.arm]
            result = runner(prompt, repo_dir, timeout_sec)
    except Exception as e:
        print(f"  [CRASH] {args.arm.upper()}/{args.instance}: {e}",
              file=sys.stderr)
        result = {"output": f"CRASH: {e}", "stderr": str(e),
                  "exit_code": -2, "wall_clock_sec": time.time() - time.time()}
    finally:
        # Always save whatever patch exists in the workspace, even after crash
        patch = extract_patch(repo_dir)
        (outdir / "patch.diff").write_text(patch, encoding="utf-8")

    (outdir / "output.log").write_text(result["output"] or "", encoding="utf-8")

    test_result = run_tests(instance, repo_dir)
    (outdir / "test_output.log").write_text(
        test_result.get("stdout", "") + "\n" + test_result.get("stderr", ""),
        encoding="utf-8",
    )

    agent_success = result["exit_code"] == 0 and len(patch.strip()) > 0
    official_pass = test_result["exit_code"] == 0

    metrics = {
        "instance_id": args.instance,
        "arm": args.arm,
        "timestamp_start": timestamp_start,
        "timestamp_end": datetime.now(timezone.utc).isoformat(),
        "wall_clock_sec": round(result.get("wall_clock_sec", 0), 1),
        "agent_exit_code": result["exit_code"],
        "agent_declared_success": agent_success,
        "local_test_pass": official_pass,
        "patch_size_bytes": len(patch.encode()),
        "patch_generated": len(patch.strip()) > 0,
        "timeout": result.get("output", "") == "TIMEOUT",
    }
    (outdir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    status = "PASS" if official_pass else ("TIMEOUT" if metrics["timeout"] else "FAIL")
    print(f"[{args.arm.upper()}] {args.instance}: {status} "
          f"({result.get('wall_clock_sec', 0):.0f}s)", file=sys.stderr)

    if not official_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
