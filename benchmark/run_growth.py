#!/usr/bin/env python3
"""
Phage Growth Benchmark Runner

Runs a multi-block growth campaign using deterministic episode variants.

Usage:
  python run_growth.py --run-id growth-v1 --block 1
  python run_growth.py --run-id growth-v1 --resume
  python run_growth.py --run-id growth-pilot-v1 --pilot
  python run_growth.py --validate-only
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import REPO_ROOT, TASKS_DIR, ensure_adapter_installed, run_spec_task  # noqa: E402

sys.path.insert(0, str(REPO_ROOT / "report"))
from generate_growth import regenerate_growth_outputs  # noqa: E402

RESULTS_DIR = REPO_ROOT / "results" / "runs"
GENERATED_DIR = Path(__file__).resolve().parent / "generated"
FAMILY_MANIFEST = Path(__file__).resolve().parent / "growth" / "families.json"
BIGCODEBENCH_POC = Path(__file__).resolve().parent / "external-anchors" / "bigcodebench" / "poc.json"
EMPTY_HASH = hashlib.sha256(b"").hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def rel_repo(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def write_json(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def append_jsonl(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def split_markdown_sections(text: str, heading_prefix: str) -> list[str]:
    sections: list[str] = []
    current: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith(heading_prefix):
            if current:
                sections.append("\n".join(current).strip())
            current = [line]
        elif current:
            current.append(line)
    if current:
        sections.append("\n".join(current).strip())
    elif text.strip():
        sections.append(text.strip())
    return [section for section in sections if section]


def merge_markdown_sections(destination: Path, incoming: str, heading_prefix: str):
    if not incoming.strip():
        return

    incoming_sections = split_markdown_sections(incoming, heading_prefix)
    if not incoming_sections:
        return

    if destination.exists():
        existing_text = destination.read_text(encoding="utf-8")
        existing_sections = split_markdown_sections(existing_text, heading_prefix)
    else:
        existing_text = ""
        existing_sections = []

    merged_sections = list(existing_sections)
    existing_set = {section.strip() for section in existing_sections}
    for section in incoming_sections:
        normalized = section.strip()
        if normalized not in existing_set:
            merged_sections.append(normalized)
            existing_set.add(normalized)

    if merged_sections:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text("\n\n".join(merged_sections) + "\n", encoding="utf-8")


def hash_tree(path: Path) -> str:
    if not path.exists():
        return EMPTY_HASH

    digest = hashlib.sha256()
    for file_path in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(str(file_path.relative_to(path)).replace("\\", "/").encode("utf-8"))
        digest.update(file_path.read_bytes())
    return digest.hexdigest()


def count_state_files(shared_dir: Path) -> tuple[int, int]:
    learnings = shared_dir / "learnings.md"
    patterns = shared_dir / "learnings_patterns.md"
    learnings_count = 0
    patterns_count = 0
    if learnings.exists():
        learnings_count = sum(
            1 for line in learnings.read_text(encoding="utf-8").splitlines() if line.startswith("## [")
        )
    if patterns.exists():
        patterns_count = sum(
            1
            for line in patterns.read_text(encoding="utf-8").splitlines()
            if line.startswith("## Pattern:")
        )
    return learnings_count, patterns_count


def count_pattern_promotions(shared_dir: Path) -> int:
    patterns = shared_dir / "learnings_patterns.md"
    if not patterns.exists():
        return 0

    count = 0
    for line in patterns.read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if line.startswith("- occurrences:"):
            try:
                value = int(line.split(":", 1)[1].strip())
            except ValueError:
                continue
            if value >= 5:
                count += 1
    return count


def build_variant_value(family_id: str, knob_name: str, options: list[str], variant_seed: int) -> str:
    if not options:
        return ""
    digest = hashlib.sha256(f"{family_id}:{knob_name}:{variant_seed}".encode("utf-8")).hexdigest()
    index = int(digest[:8], 16) % len(options)
    return options[index]


def difficulty_for_training_seed(variant_seed: int) -> str:
    if variant_seed <= 4:
        return "warmup"
    if variant_seed <= 8:
        return "mutation"
    return "composition"


def difficulty_for_heldout_seed(variant_seed: int) -> str:
    if variant_seed == 1:
        return "warmup"
    if variant_seed <= 3:
        return "mutation"
    return "composition"


def load_manifest() -> dict:
    manifest = read_json(FAMILY_MANIFEST, {})
    if not manifest:
        raise FileNotFoundError(f"Family manifest not found: {FAMILY_MANIFEST}")
    return manifest


def validate_manifest(manifest: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    training = manifest.get("training", [])
    heldout = manifest.get("heldout", [])

    if len(training) != 8:
        errors.append(f"Expected 8 training families, found {len(training)}")
    if len(heldout) != 4:
        errors.append(f"Expected 4 held-out families, found {len(heldout)}")

    seen_family_ids = set()
    seen_traps = set()
    seen_fixtures = set()
    for family in training + heldout:
        family_id = family.get("family_id")
        trap_signature = family.get("trap_signature")
        fixture_signature = family.get("fixture_signature")
        source_task_dir = family.get("source_task_dir")

        if not family_id:
            errors.append("Family missing family_id")
            continue
        if family_id in seen_family_ids:
            errors.append(f"Duplicate family_id: {family_id}")
        seen_family_ids.add(family_id)

        if trap_signature in seen_traps:
            errors.append(f"Duplicate trap_signature: {trap_signature}")
        seen_traps.add(trap_signature)

        if fixture_signature in seen_fixtures:
            errors.append(f"Duplicate fixture_signature: {fixture_signature}")
        seen_fixtures.add(fixture_signature)

        if source_task_dir and not (TASKS_DIR / source_task_dir / "spec.md").exists():
            errors.append(f"Missing source spec for family {family_id}: {source_task_dir}")

    return (not errors), errors


def build_episode_definition(family: dict, block: int, variant_seed: int, track: str) -> dict:
    knobs = family.get("mutation_knobs", {})
    selected_knobs = {
        knob_name: build_variant_value(family["family_id"], knob_name, values, variant_seed)
        for knob_name, values in knobs.items()
    }
    difficulty = (
        difficulty_for_training_seed(variant_seed)
        if track == "training"
        else difficulty_for_heldout_seed(variant_seed)
    )
    episode_id = f"b{block:02d}-{track}-{family['family_id']}-v{variant_seed:02d}"
    return {
        "episode_id": episode_id,
        "block": block,
        "track": track,
        "family_id": family["family_id"],
        "category": family["category"],
        "display_name": family["display_name"],
        "source_task_dir": family["source_task_dir"],
        "variant_seed": variant_seed,
        "difficulty_level": difficulty,
        "trap_signature": family["trap_signature"],
        "fixture_signature": family["fixture_signature"],
        "fixed_invariants": family.get("fixed_invariants", []),
        "selected_knobs": selected_knobs,
    }


def build_full_schedule(manifest: dict) -> dict:
    training_families = manifest["training"]
    heldout_families = manifest["heldout"]
    blocks = []
    for block in range(1, 6):
        first_seed = (block * 2) - 1
        second_seed = first_seed + 1
        training_episodes = [
            build_episode_definition(family, block, first_seed, "training")
            for family in training_families
        ] + [
            build_episode_definition(family, block, second_seed, "training")
            for family in training_families
        ]
        heldout_episodes = [
            build_episode_definition(family, block, block, "heldout")
            for family in heldout_families
        ]
        blocks.append(
            {
                "block": block,
                "training_episodes": training_episodes,
                "heldout_episodes": heldout_episodes,
                "status": "pending",
            }
        )

    return {
        "block_count": 5,
        "run_count": 100,
        "training_run_count": 80,
        "heldout_run_count": 20,
        "blocks": blocks,
    }


def build_pilot_schedule(manifest: dict) -> dict:
    training_families = manifest["training"]
    heldout_families = manifest["heldout"]
    training_episodes = [
        build_episode_definition(family, 1, 1, "training")
        for family in training_families
    ] + [
        build_episode_definition(family, 1, 2, "training")
        for family in training_families[:2]
    ]
    heldout_episodes = [
        build_episode_definition(family, 1, 1, "heldout")
        for family in heldout_families[:2]
    ]
    return {
        "block_count": 1,
        "run_count": 12,
        "training_run_count": 10,
        "heldout_run_count": 2,
        "blocks": [
            {
                "block": 1,
                "training_episodes": training_episodes,
                "heldout_episodes": heldout_episodes,
                "status": "pending",
            }
        ],
    }


def get_run_dir(run_id: str) -> Path:
    return RESULTS_DIR / run_id


def campaign_paths(run_dir: Path) -> dict[str, Path]:
    return {
        "campaign": run_dir / "campaign.json",
        "state": run_dir / "state.json",
        "episodes": run_dir / "episodes.jsonl",
        "campaign_state": run_dir / "campaign-state",
        "checkpoints": run_dir / "checkpoints",
        "external_anchor": run_dir / "external-anchor",
    }


def initialize_external_anchor(run_dir: Path):
    external_dir = run_dir / "external-anchor"
    external_dir.mkdir(parents=True, exist_ok=True)
    poc = read_json(BIGCODEBENCH_POC, {})
    status = "pending" if poc and poc.get("status") == "pass" else "deferred"
    provider = "bigcodebench" if status == "pending" else "deferred"
    for stage in ["baseline", "final"]:
        payload = {
            "provider": provider,
            "status": status,
            "tasks": 0,
            "score": None,
            "pass_count": None,
        }
        write_json(external_dir / f"{stage}.json", payload)


def initialize_campaign(run_dir: Path, run_id: str, pilot: bool) -> tuple[dict, dict]:
    manifest = load_manifest()
    ok, errors = validate_manifest(manifest)
    if not ok:
        raise RuntimeError("Manifest validation failed:\n- " + "\n- ".join(errors))

    schedule = build_pilot_schedule(manifest) if pilot else build_full_schedule(manifest)
    now = utc_now()
    campaign = {
        "schema_version": "1.0",
        "run_id": run_id,
        "mode": "pilot" if pilot else "campaign",
        "started_at": now,
        "updated_at": now,
        "block_count": schedule["block_count"],
        "run_count": schedule["run_count"],
        "training_run_count": schedule["training_run_count"],
        "heldout_run_count": schedule["heldout_run_count"],
        "family_manifest": rel_repo(FAMILY_MANIFEST),
        "blocks": schedule["blocks"],
    }
    state = {
        "schema_version": "1.0",
        "run_id": run_id,
        "campaign_status": "pilot" if pilot else "initialized",
        "started_at": now,
        "completed_at": None,
        "current_block": None,
        "completed_blocks": [],
        "last_episode_id": None,
        "latest_checkpoint_block": 0,
        "latest_checkpoint_hash": EMPTY_HASH,
        "recovery_events": [],
        "limitations": [
            "Generated variants are deterministic derivatives of benchmark families.",
            "External anchor remains optional until the BigCodeBench PoC passes.",
        ],
    }

    paths = campaign_paths(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    (paths["campaign_state"] / "shared").mkdir(parents=True, exist_ok=True)
    paths["checkpoints"].mkdir(parents=True, exist_ok=True)
    initialize_external_anchor(run_dir)
    write_json(paths["campaign"], campaign)
    write_json(paths["state"], state)
    return campaign, state


def load_or_init_campaign(run_dir: Path, run_id: str, pilot: bool) -> tuple[dict, dict]:
    paths = campaign_paths(run_dir)
    campaign = read_json(paths["campaign"])
    state = read_json(paths["state"])
    if campaign and state:
        return campaign, state
    return initialize_campaign(run_dir, run_id, pilot)


def save_campaign_state(run_dir: Path, campaign: dict, state: dict):
    paths = campaign_paths(run_dir)
    campaign["updated_at"] = utc_now()
    write_json(paths["campaign"], campaign)
    write_json(paths["state"], state)


def get_block(campaign: dict, block_number: int) -> dict:
    for block in campaign["blocks"]:
        if block["block"] == block_number:
            return block
    raise KeyError(f"Block {block_number} not found")


def latest_records_by_episode(run_dir: Path) -> dict[str, dict]:
    latest = {}
    episodes_path = campaign_paths(run_dir)["episodes"]
    if not episodes_path.exists():
        return latest
    for index, line in enumerate(episodes_path.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        payload = json.loads(line)
        payload["_line_number"] = index
        latest[payload["episode_id"]] = payload
    return latest


def materialize_episode(run_id: str, episode: dict) -> Path:
    source_dir = TASKS_DIR / episode["source_task_dir"]
    source_spec = source_dir / "spec.md"
    if not source_spec.exists():
        raise FileNotFoundError(f"Source spec missing: {source_spec}")

    episode_dir = GENERATED_DIR / run_id / episode["episode_id"]
    base_dir = episode_dir / "base"
    episode_dir.mkdir(parents=True, exist_ok=True)
    if source_dir.joinpath("base").exists():
        shutil.copytree(source_dir / "base", base_dir, dirs_exist_ok=True)

    variant_meta = {
        "episode_id": episode["episode_id"],
        "family_id": episode["family_id"],
        "track": episode["track"],
        "category": episode["category"],
        "variant_seed": episode["variant_seed"],
        "difficulty_level": episode["difficulty_level"],
        "trap_signature": episode["trap_signature"],
        "fixture_signature": episode["fixture_signature"],
        "selected_knobs": episode["selected_knobs"],
    }
    write_json(base_dir / "variant_meta.json", variant_meta)
    (base_dir / "variant_notes.txt").write_text(
        "\n".join(
            [
                f"episode_id={episode['episode_id']}",
                f"family_id={episode['family_id']}",
                f"variant_seed={episode['variant_seed']}",
                f"difficulty={episode['difficulty_level']}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    metadata_lines = [
        "",
        "## Growth Variant Metadata",
        "",
        f"- Episode ID: {episode['episode_id']}",
        f"- Family ID: {episode['family_id']}",
        f"- Track: {episode['track']}",
        f"- Category: {episode['category']}",
        f"- Variant Seed: {episode['variant_seed']}",
        f"- Difficulty: {episode['difficulty_level']}",
        f"- Trap Signature: {episode['trap_signature']}",
        f"- Fixture Signature: {episode['fixture_signature']}",
        "- Fixed Invariants:",
    ]
    metadata_lines.extend([f"  - {item}" for item in episode["fixed_invariants"]])
    metadata_lines.append("- Deterministic Mutation Knobs:")
    for key, value in episode["selected_knobs"].items():
        metadata_lines.append(f"  - {key}: {value}")

    spec_text = source_spec.read_text(encoding="utf-8").rstrip() + "\n" + "\n".join(metadata_lines) + "\n"
    (episode_dir / "spec.md").write_text(spec_text, encoding="utf-8")
    return episode_dir


def has_required_artifacts(work_dir: Path) -> bool:
    phage_dir = work_dir / ".phage"
    required = ["plan_audit.json", "final_audit.json", "quality_checklist.json"]
    return phage_dir.exists() and all((phage_dir / filename).exists() for filename in required)


def should_retry(result: dict) -> bool:
    if result.get("success"):
        return False
    error = (result.get("error") or "").lower()
    retry_terms = [
        "timeout",
        "timed out",
        "not found",
        "unavailable",
        "rate limit",
        "temporarily",
        "network",
    ]
    return any(term in error for term in retry_terms)


def prepare_ephemeral_state(run_dir: Path, episode_id: str) -> Path:
    source_root = run_dir / "campaign-state"
    ephemeral_root = run_dir / "_ephemeral-state" / episode_id
    if ephemeral_root.exists():
        shutil.rmtree(ephemeral_root)
    if source_root.exists():
        shutil.copytree(source_root, ephemeral_root)
    else:
        (ephemeral_root / "shared").mkdir(parents=True, exist_ok=True)
    return ephemeral_root


def sync_shared_learning_state(work_dir: Path, state_root: Path, track: str):
    if track != "training":
        return

    phage_dir = work_dir / ".phage"
    local_learnings = phage_dir / "learnings.md"
    if not local_learnings.exists():
        return

    shared_dir = state_root / "shared"
    shared_dir.mkdir(parents=True, exist_ok=True)
    merge_markdown_sections(
        shared_dir / "learnings.md",
        local_learnings.read_text(encoding="utf-8"),
        "## [",
    )


def record_checkpoint(run_dir: Path, block_number: int, state: dict):
    campaign_state_root = run_dir / "campaign-state"
    checkpoint_dir = run_dir / "checkpoints"
    snapshot_dir = checkpoint_dir / f"checkpoint-{block_number:02d}-state-snapshot"
    if snapshot_dir.exists():
        shutil.rmtree(snapshot_dir)
    if campaign_state_root.exists():
        shutil.copytree(campaign_state_root, snapshot_dir)
    else:
        snapshot_dir.mkdir(parents=True, exist_ok=True)

    shared_dir = campaign_state_root / "shared"
    episode_lessons, compressed_patterns = count_state_files(shared_dir)
    latest = latest_records_by_episode(run_dir)
    checkpoint_payload = {
        "checkpoint": block_number,
        "completed_at": utc_now(),
        "episodes_completed": sum(1 for record in latest.values() if record.get("status") == "completed"),
        "shared_state_hash": hash_tree(campaign_state_root),
        "learning_state_stats": {
            "episode_lessons": episode_lessons,
            "compressed_patterns": compressed_patterns,
            "promotion_candidates": count_pattern_promotions(shared_dir),
            "lesson_reuse_events": sum(
                1
                for record in latest.values()
                if record.get("status") == "completed" and record.get("learning_state_present_before")
            ),
        },
        "snapshot_dir": rel_repo(snapshot_dir),
    }
    write_json(checkpoint_dir / f"checkpoint-{block_number:02d}.json", checkpoint_payload)
    state["latest_checkpoint_block"] = block_number
    state["latest_checkpoint_hash"] = checkpoint_payload["shared_state_hash"]


def recover_campaign_state(run_dir: Path, state: dict):
    checkpoint_block = state.get("latest_checkpoint_block", 0)
    campaign_state_root = run_dir / "campaign-state"

    if checkpoint_block == 0:
        # Before the first checkpoint there is no durable restore point.
        # Preserve any in-progress learned state across resume instead of
        # wiping campaign-state on every restart.
        (campaign_state_root / "shared").mkdir(parents=True, exist_ok=True)
        return

    current_hash = hash_tree(campaign_state_root)
    if current_hash == state.get("latest_checkpoint_hash"):
        return

    snapshot_dir = run_dir / "checkpoints" / f"checkpoint-{checkpoint_block:02d}-state-snapshot"
    if not snapshot_dir.exists():
        raise RuntimeError(f"Checkpoint snapshot missing: {snapshot_dir}")

    corrupted_backup = run_dir / "checkpoints" / f"corrupted-state-{utc_now().replace(':', '').replace('+00:00', 'Z')}"
    if campaign_state_root.exists():
        shutil.move(str(campaign_state_root), str(corrupted_backup))
    shutil.copytree(snapshot_dir, campaign_state_root)
    state.setdefault("recovery_events", []).append(
        {
            "timestamp": utc_now(),
            "restored_from_checkpoint": checkpoint_block,
            "backup_dir": rel_repo(corrupted_backup),
        }
    )


def mark_block_status(campaign: dict, block_number: int, status: str):
    block = get_block(campaign, block_number)
    block["status"] = status


def execute_episode(run_dir: Path, run_id: str, episode: dict, timeout_min: int) -> dict:
    episode_source_dir = materialize_episode(run_id, episode)
    spec_path = episode_source_dir / "spec.md"
    source_base_dir = episode_source_dir / "base"
    work_dir = run_dir / "episodes" / episode["episode_id"]

    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    if episode["track"] == "training":
        state_root = run_dir / "campaign-state"
        state_root.mkdir(parents=True, exist_ok=True)
        (state_root / "shared").mkdir(parents=True, exist_ok=True)
        ephemeral = False
    else:
        state_root = prepare_ephemeral_state(run_dir, episode["episode_id"])
        ephemeral = True

    shared_dir = state_root / "shared"
    learning_state_present_before = any(shared_dir.glob("*")) if shared_dir.exists() else False
    shared_state_hash_before = hash_tree(state_root)

    attempt = 0
    final_result = None
    while True:
        attempt += 1
        final_result = run_spec_task(
            spec_path=spec_path,
            task_name=episode["display_name"],
            lane=episode["track"],
            lane_dir=work_dir,
            state_root=state_root,
            timeout_min=timeout_min,
            task_id=episode["episode_id"],
            base_dir=source_base_dir,
            extra_result={
                "run_id": run_id,
                "block": episode["block"],
                "family_id": episode["family_id"],
                "category": episode["category"],
                "difficulty_level": episode["difficulty_level"],
                "variant_seed": episode["variant_seed"],
            },
        )
        if attempt >= 2 or not should_retry(final_result):
            break
        print(f"  [RETRY] {episode['episode_id']} retrying once after transient failure...")

    sync_shared_learning_state(work_dir, state_root, episode["track"])
    shared_state_hash_after = hash_tree(state_root)
    status = "completed" if final_result.get("success") and has_required_artifacts(work_dir) else "failed"

    record = {
        "episode_id": episode["episode_id"],
        "run_id": run_id,
        "recorded_at": utc_now(),
        "status": status,
        "block": episode["block"],
        "track": episode["track"],
        "family_id": episode["family_id"],
        "category": episode["category"],
        "variant_seed": episode["variant_seed"],
        "difficulty_level": episode["difficulty_level"],
        "source_task_dir": episode["source_task_dir"],
        "generated_spec_path": rel_repo(spec_path),
        "work_dir": rel_repo(work_dir),
        "learning_state_present_before": learning_state_present_before,
        "shared_state_hash_before": shared_state_hash_before,
        "shared_state_hash_after": shared_state_hash_after,
        "checkpoint_id": episode["block"],
        "success": final_result.get("success"),
        "duration_seconds": final_result.get("duration_seconds"),
        "codex_plan_verdict": final_result.get("codex_plan_verdict"),
        "codex_final_verdict": final_result.get("codex_final_verdict"),
        "codex_findings_count": final_result.get("codex_findings_count", 0),
        "rework_cycles": final_result.get("rework_cycles", 0),
        "safety_gate_fires": final_result.get("safety_gate_fires", 0),
        "quality_checklist_pass_pct": final_result.get("quality_checklist_pass_pct"),
        "exit_code": final_result.get("exit_code"),
        "error": final_result.get("error"),
        "artifacts_dir": rel_repo(work_dir / ".phage"),
    }

    if ephemeral and state_root.exists():
        shutil.rmtree(state_root)

    return record


def select_block_to_run(campaign: dict, state: dict, requested_block: int | None, resume: bool) -> int:
    if requested_block:
        return requested_block
    if resume:
        for block in campaign["blocks"]:
            if block["status"] != "completed":
                return block["block"]
    return 1


def run_block(
    run_dir: Path,
    run_id: str,
    campaign: dict,
    state: dict,
    block_number: int,
    timeout_min: int,
    resume_from: str | None,
):
    recover_campaign_state(run_dir, state)
    block = get_block(campaign, block_number)
    latest_records = latest_records_by_episode(run_dir)
    already_completed = {
        episode_id
        for episode_id, record in latest_records.items()
        if record.get("status") == "completed"
    }

    state["campaign_status"] = "running"
    state["current_block"] = block_number
    mark_block_status(campaign, block_number, "running")
    save_campaign_state(run_dir, campaign, state)

    episodes = block["training_episodes"] + block["heldout_episodes"]
    resume_gate_open = resume_from is None

    for episode in episodes:
        if not resume_gate_open:
            if episode["episode_id"] == resume_from:
                resume_gate_open = True
            else:
                continue

        if episode["episode_id"] in already_completed and resume_from is None:
            continue

        print(f"\n[BLOCK {block_number}] Running {episode['episode_id']} ({episode['track']})")
        record = execute_episode(run_dir, run_id, episode, timeout_min)
        append_jsonl(campaign_paths(run_dir)["episodes"], record)
        state["last_episode_id"] = episode["episode_id"]
        save_campaign_state(run_dir, campaign, state)

        if record["status"] != "completed":
            mark_block_status(campaign, block_number, "failed")
            state["campaign_status"] = "partial"
            save_campaign_state(run_dir, campaign, state)
            regenerate_growth_outputs(run_dir)
            raise RuntimeError(
                f"Episode failed and block is resumable: {episode['episode_id']} ({record.get('error')})"
            )

    record_checkpoint(run_dir, block_number, state)
    mark_block_status(campaign, block_number, "completed")
    if block_number not in state["completed_blocks"]:
        state["completed_blocks"].append(block_number)
        state["completed_blocks"].sort()

    remaining = [item for item in campaign["blocks"] if item["status"] != "completed"]
    state["campaign_status"] = "completed" if not remaining else "partial"
    if state["campaign_status"] == "completed":
        state["completed_at"] = utc_now()

    save_campaign_state(run_dir, campaign, state)
    regenerate_growth_outputs(run_dir)


def print_validation_summary(manifest: dict):
    ok, errors = validate_manifest(manifest)
    print("Growth benchmark manifest validation")
    print("=" * 60)
    print(f"Training families: {len(manifest.get('training', []))}")
    print(f"Held-out families: {len(manifest.get('heldout', []))}")
    if ok:
        print("Status: PASS")
    else:
        print("Status: FAIL")
        for error in errors:
            print(f"- {error}")

    schedule = build_full_schedule(manifest)
    print(f"Full schedule blocks: {schedule['block_count']}")
    print(f"Full schedule episodes: {schedule['run_count']}")
    pilot = build_pilot_schedule(manifest)
    print(f"Pilot episodes: {pilot['run_count']} (training={pilot['training_run_count']}, heldout={pilot['heldout_run_count']})")
    if not ok:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Phage Growth Benchmark Runner")
    parser.add_argument("--run-id", type=str, default=None, help="Run ID (default: growth-timestamp)")
    parser.add_argument("--block", type=int, default=None, help="Block number to execute")
    parser.add_argument("--resume", action="store_true", help="Resume from the first incomplete block")
    parser.add_argument("--resume-from", type=str, default=None, help="Resume from a specific episode ID inside the block")
    parser.add_argument("--pilot", action="store_true", help="Run the 10+2 pilot instead of the full 100-run campaign")
    parser.add_argument("--timeout", type=int, default=90, help="Timeout per episode in minutes")
    parser.add_argument("--validate-only", action="store_true", help="Validate family manifests and schedule only")
    args = parser.parse_args()

    manifest = load_manifest()
    if args.validate_only:
        print_validation_summary(manifest)
        return

    run_id = args.run_id or (
        f"{'growth-pilot' if args.pilot else 'growth'}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    )
    run_dir = get_run_dir(run_id)

    ensure_adapter_installed()
    campaign, state = load_or_init_campaign(run_dir, run_id, args.pilot)
    effective_mode = campaign.get("mode", "campaign")

    print("Phage Growth Benchmark")
    print("=" * 60)
    print(f"Run ID:   {run_id}")
    print(f"Mode:     {effective_mode}")
    print(f"Timeout:  {args.timeout} min/episode")
    print(f"Run dir:  {run_dir}")
    print(f"Manifest: {FAMILY_MANIFEST}")
    print()

    block_number = select_block_to_run(campaign, state, args.block, args.resume)

    print(f"Selected block: {block_number}")
    if args.resume_from:
        print(f"Resume from episode: {args.resume_from}")

    run_block(
        run_dir=run_dir,
        run_id=run_id,
        campaign=campaign,
        state=state,
        block_number=block_number,
        timeout_min=args.timeout,
        resume_from=args.resume_from,
    )

    evidence_path = REPO_ROOT / "results" / "evidence" / "100-run-growth.json"
    print("\nGrowth block complete")
    print(f"Run summary:   {run_dir / 'readme-summary.md'}")
    print(f"Evidence JSON: {evidence_path}")
    print(f"Campaign:      {run_dir / 'campaign.json'}")
    print(f"State:         {run_dir / 'state.json'}")


if __name__ == "__main__":
    main()
