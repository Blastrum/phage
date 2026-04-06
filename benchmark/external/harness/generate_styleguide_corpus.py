#!/usr/bin/env python3
"""Generate style guide violation corpus for Phage learning benchmark.

Uses GPT-4o to generate Python code snippets that contain specific
pylint-detectable style violations from the Google Python Style Guide.

Usage:
  python generate_styleguide_corpus.py --dry-run   # Show prompts only
  python generate_styleguide_corpus.py --pilot      # 3 rules x 2 violations
  python generate_styleguide_corpus.py --full       # All rules x 5 violations
"""

import argparse
import ast
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# --- Rule Definitions ---

RULES = [
    {
        "rule_id": "C0103",
        "symbol": "invalid-name",
        "description": "Function or variable name doesn't conform to snake_case naming style",
        "style_guide_section": "3.16 Naming",
        "taxonomy": "refactor/incomplete-rename",
        "pylint_args": ["--disable=all", "--enable=C0103"],
    },
    {
        "rule_id": "C0114",
        "symbol": "missing-module-docstring",
        "description": "Module has no docstring",
        "style_guide_section": "3.8 Comments and Docstrings",
        "taxonomy": "plan/underspecified-output",
        "pylint_args": ["--disable=all", "--enable=C0114"],
    },
    {
        "rule_id": "C0116",
        "symbol": "missing-function-docstring",
        "description": "Function or method has no docstring",
        "style_guide_section": "3.8 Comments and Docstrings",
        "taxonomy": "plan/underspecified-output",
        "pylint_args": ["--disable=all", "--enable=C0116"],
    },
    {
        "rule_id": "C0301",
        "symbol": "line-too-long",
        "description": "Line is longer than 80 characters",
        "style_guide_section": "3.2 Line Length",
        "taxonomy": "refactor/stale-import",
        "pylint_args": ["--disable=all", "--enable=C0301", "--max-line-length=80"],
    },
    {
        "rule_id": "C0411",
        "symbol": "wrong-import-order",
        "description": "Imports are not grouped or ordered correctly (stdlib, third-party, local)",
        "style_guide_section": "3.13 Imports",
        "taxonomy": "api/breaking-change",
        "pylint_args": ["--disable=all", "--enable=C0411"],
    },
    {
        "rule_id": "W0611",
        "symbol": "unused-import",
        "description": "Imported module is not used in the file",
        "style_guide_section": "3.13 Imports",
        "taxonomy": "refactor/stale-import",
        "pylint_args": ["--disable=all", "--enable=W0611"],
    },
    {
        "rule_id": "W0612",
        "symbol": "unused-variable",
        "description": "Variable is defined but never used",
        "style_guide_section": "-",
        "taxonomy": "refactor/incomplete-rename",
        "pylint_args": ["--disable=all", "--enable=W0612"],
    },
    {
        "rule_id": "R0902",
        "symbol": "too-many-instance-attributes",
        "description": "Class has too many instance attributes (max 7)",
        "style_guide_section": "3.12 Properties",
        "taxonomy": "performance/unnecessary-work",
        "pylint_args": ["--disable=all", "--enable=R0902", "--max-attributes=7"],
    },
    {
        "rule_id": "R0913",
        "symbol": "too-many-arguments",
        "description": "Function has too many arguments (max 5)",
        "style_guide_section": "-",
        "taxonomy": "api/wrong-default",
        "pylint_args": ["--disable=all", "--enable=R0913", "--max-args=5"],
    },
    {
        "rule_id": "R1705",
        "symbol": "no-else-return",
        "description": "Unnecessary else after return statement",
        "style_guide_section": "-",
        "taxonomy": "logic/missing-branch",
        "pylint_args": ["--disable=all", "--enable=R1705"],
    },
]

# Calibration uses rules at index 0, 5, 9 (C0103, W0611, R1705)
CALIBRATION_RULE_INDICES = [0, 5, 9]

GENERATOR_MODEL = "gpt-4o-2024-08-06"
TEMPERATURE = 0.8
MAX_GENERATION_ATTEMPTS = 3

PROMPT_TEMPLATE = """\
You are a Python developer writing realistic code that contains
a specific style violation.

Rule: {description}
Pylint ID: {rule_id} ({symbol})

Write a self-contained Python file (30-80 lines) that:
1. Implements a plausible utility function or class
2. Contains EXACTLY ONE instance of the specified violation
3. Is otherwise well-written and correct
4. Does NOT contain any other pylint warnings or convention issues
5. Uses only standard library imports

The violation should be subtle -- not an obvious mistake, but the
kind of thing a developer might write in a real codebase.

Output only the Python code, no explanations or markdown fences.
"""  # noqa: E501


def get_corpus_dir():
    return Path(__file__).parent.parent / "styleguide_corpus"


def build_prompt(rule: dict) -> str:
    return PROMPT_TEMPLATE.format(
        description=rule["description"],
        rule_id=rule["rule_id"],
        symbol=rule["symbol"],
    )


def save_prompt(rule: dict, corpus_dir: Path):
    prompt_dir = corpus_dir / "generation_prompts"
    prompt_dir.mkdir(parents=True, exist_ok=True)
    prompt_file = prompt_dir / f"{rule['rule_id']}.txt"
    prompt_file.write_text(build_prompt(rule), encoding="utf-8")


def validate_snippet(code: str, rule: dict, tmp_dir: Path) -> dict:
    """Validate a generated snippet against pylint and syntax."""
    tmp_file = tmp_dir / "validate_snippet.py"
    tmp_file.write_text(code, encoding="utf-8")

    # 1. Syntax check
    try:
        ast.parse(code)
    except SyntaxError as e:
        return {"valid": False, "reason": f"syntax_error: {e}"}

    # 2. Target rule check
    result = subprocess.run(
        ["pylint", *rule["pylint_args"], "--score=no", str(tmp_file)],
        capture_output=True, text=True, timeout=30,
    )
    target_messages = len([
        line for line in result.stdout.strip().split("\n")
        if line.strip() and rule["rule_id"].lower() in line.lower()
    ])

    if target_messages == 0:
        return {"valid": False, "reason": "no_target_violation_detected"}
    if target_messages > 1:
        return {"valid": False, "reason": f"multiple_violations: {target_messages}"}

    return {
        "valid": True,
        "target_rule_messages": target_messages,
        "other_messages": 0,
        "syntax_valid": True,
    }


def generate_snippet_api(rule: dict, violation_index: int) -> str:
    """Call OpenAI API to generate a violation snippet."""
    try:
        from openai import OpenAI
    except ImportError:
        print("ERROR: openai package not installed. Run: pip install openai")
        sys.exit(1)

    client = OpenAI()
    prompt = build_prompt(rule)

    response = client.chat.completions.create(
        model=GENERATOR_MODEL,
        temperature=TEMPERATURE,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()


def save_snippet(code: str, rule: dict, violation_index: int,
                 validation: dict, attempts: int, corpus_dir: Path):
    """Save snippet and metadata to corpus directory."""
    rule_dir = corpus_dir / "violations" / rule["rule_id"]
    rule_dir.mkdir(parents=True, exist_ok=True)

    # Save code
    code_file = rule_dir / f"v{violation_index}.py"
    code_file.write_text(code, encoding="utf-8")

    # Save metadata
    meta = {
        "rule_id": rule["rule_id"],
        "violation_index": violation_index,
        "generator_model": GENERATOR_MODEL,
        "temperature": TEMPERATURE,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "seed": None,
        "pylint_validation": {
            "target_rule_messages": validation.get("target_rule_messages", 0),
            "other_messages": validation.get("other_messages", 0),
            "syntax_valid": validation.get("syntax_valid", False),
        },
        "generation_attempts": attempts,
    }
    meta_file = rule_dir / f"v{violation_index}_meta.json"
    meta_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")


def save_rules_json(rules: list, corpus_dir: Path):
    """Save rules definition to corpus."""
    rules_data = []
    for r in rules:
        rules_data.append({
            "rule_id": r["rule_id"],
            "symbol": r["symbol"],
            "description": r["description"],
            "style_guide_section": r["style_guide_section"],
            "taxonomy": r["taxonomy"],
            "pylint_args": r["pylint_args"],
        })
    rules_file = corpus_dir / "rules.json"
    rules_file.write_text(json.dumps(rules_data, indent=2), encoding="utf-8")


def save_version(corpus_dir: Path):
    version_file = corpus_dir / "VERSION"
    version_file.write_text("1.0.0\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate style guide violation corpus")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true",
                      help="Show generation prompts only, no API calls")
    mode.add_argument("--pilot", action="store_true",
                      help="Generate calibration corpus (3 rules x 2 violations)")
    mode.add_argument("--full", action="store_true",
                      help="Generate full corpus (10 rules x 5 violations)")
    args = parser.parse_args()

    corpus_dir = get_corpus_dir()

    if args.dry_run:
        print("=== DRY RUN: Showing generation prompts ===\n")
        for rule in RULES:
            print(f"--- {rule['rule_id']} ({rule['symbol']}) ---")
            print(f"Taxonomy: {rule['taxonomy']}")
            print(f"Pylint args: {' '.join(rule['pylint_args'])}")
            print()
            print(build_prompt(rule))
            print("=" * 60)
        print(f"\nTotal rules: {len(RULES)}")
        print(f"Calibration rules: {[RULES[i]['rule_id'] for i in CALIBRATION_RULE_INDICES]}")
        return

    # Determine which rules and how many violations
    if args.pilot:
        selected_rules = [RULES[i] for i in CALIBRATION_RULE_INDICES]
        violations_per_rule = 2
        print(f"=== PILOT: {len(selected_rules)} rules x {violations_per_rule} violations ===")
    else:
        selected_rules = RULES
        violations_per_rule = 5
        print(f"=== FULL: {len(selected_rules)} rules x {violations_per_rule} violations ===")

    # Create corpus directory
    corpus_dir.mkdir(parents=True, exist_ok=True)
    save_rules_json(selected_rules, corpus_dir)
    save_version(corpus_dir)

    # Save all prompts
    for rule in selected_rules:
        save_prompt(rule, corpus_dir)

    # Generate snippets
    import tempfile
    tmp_dir = Path(tempfile.mkdtemp(prefix="styleguide_validate_"))
    total = len(selected_rules) * violations_per_rule
    generated = 0
    failed = 0

    for rule in selected_rules:
        for vi in range(1, violations_per_rule + 1):
            print(f"\n[{generated+1}/{total}] {rule['rule_id']} v{vi}...", end=" ")

            for attempt in range(1, MAX_GENERATION_ATTEMPTS + 1):
                code = generate_snippet_api(rule, vi)
                validation = validate_snippet(code, rule, tmp_dir)

                if validation["valid"]:
                    save_snippet(code, rule, vi, validation, attempt, corpus_dir)
                    print(f"OK (attempt {attempt})")
                    generated += 1
                    break
                else:
                    print(f"RETRY({validation['reason']})", end=" ")
            else:
                # All attempts failed — save last attempt anyway with metadata
                save_snippet(code, rule, vi, validation, MAX_GENERATION_ATTEMPTS, corpus_dir)
                print(f"FAILED after {MAX_GENERATION_ATTEMPTS} attempts")
                failed += 1
                generated += 1

    print(f"\n=== Done: {generated} snippets, {failed} failed validation ===")
    print(f"Corpus: {corpus_dir}")


if __name__ == "__main__":
    main()
