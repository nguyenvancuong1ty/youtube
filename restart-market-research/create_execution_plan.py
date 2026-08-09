#!/usr/bin/env python3
"""Create a renderer-aware execution plan from a Stage 4 shot manifest.

The narration timeline remains the source of truth.  This plan decides which
renderer supplies each visual beat and records any trim required to fit a
fixed-duration generative clip back to that timeline.
"""
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PRODUCTION_ROOT = ROOT / "production"
FLOW_BUCKETS = (4, 6, 8, 10)


def flow_duration(target_duration: float) -> int:
    for duration in FLOW_BUCKETS:
        if target_duration <= duration:
            return duration
    return FLOW_BUCKETS[-1]


def classify(shot: dict, modality: str, anchor_type: str) -> dict:
    target = round(float(shot["duration"]), 3)

    if target < 2:
        return {
            "strategy": "remotion_composition",
            "renderer": "Remotion",
            "composition_mode": "still_motion",
            "template": "hud_impact",
            "source_duration": target,
            "asset_requirements": ["editorial_plate", "hud_graphic"],
            "motion_preset": "impact_hold",
            "reason": "Beat dưới 2 giây dùng Remotion để giữ timing từng frame; không gọi model video.",
        }

    if modality == "CARTOGRAPHIC_INFOGRAPHIC":
        return {
            "strategy": "remotion_composition",
            "renderer": "Remotion",
            "composition_mode": "infographic",
            "template": "cartographic_data",
            "source_duration": target,
            "asset_requirements": ["data_copy", "hud_graphic"],
            "motion_preset": "kinetic_infographic",
            "reason": "Bản đồ và số liệu cần typography, số đo và timeline xác định.",
        }

    if modality == "BIO_MEDICAL_3D":
        return {
            "strategy": "remotion_composition",
            "renderer": "Remotion",
            "composition_mode": "infographic",
            "template": "medical_explainer",
            "source_duration": target,
            "asset_requirements": ["medical_plate", "hud_graphic"],
            "motion_preset": "clinical_layer_reveal",
            "reason": "Giải thích y-sinh và HUD ổn định hơn khi dựng theo composition.",
        }

    if modality == "CHARACTER_PERFORMANCE":
        return {
            "strategy": "remotion_composition",
            "renderer": "Remotion",
            "composition_mode": "2p5d_broll",
            "template": "character_cutout",
            "source_duration": target,
            "asset_requirements": ["character_friend_anchor.jpg", "environment_plate"],
            "motion_preset": "character_parallax",
            "reason": "Giữ nhân vật 3D nhất quán trong Remotion, tránh drift hoặc lỗi policy khi gen người qua nhiều frame.",
        }

    source = flow_duration(target)
    return {
        "strategy": "flow_video",
        "renderer": "Google Flow",
        "composition_mode": None,
        "template": "reference_guided_video",
        "source_duration": source,
        "asset_requirements": ["reference_anchor"] if anchor_type != "none" else [],
        "motion_preset": "cinematic_motion",
        "reason": "Cảnh môi trường hoặc wildlife hưởng lợi từ chuyển động sinh tự nhiên.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a renderer-aware production plan.")
    parser.add_argument("--project", required=True, help="Production folder name.")
    parser.add_argument("--force", action="store_true", help="Replace an existing execution plan.")
    args = parser.parse_args()

    project_dir = PRODUCTION_ROOT / args.project
    shot_plan_path = project_dir / "shot_plan_stage4_rich.json"
    prompt_vault_path = project_dir / "STAGE_6_PROMPT_VAULT.json"
    output_path = project_dir / "execution_plan.json"

    if output_path.exists() and not args.force:
        raise SystemExit(f"Refusing to overwrite {output_path}. Use --force to regenerate it.")
    if not shot_plan_path.exists():
        raise SystemExit(f"Missing {shot_plan_path}")

    shots = json.loads(shot_plan_path.read_text(encoding="utf-8")).get("shots", [])
    vault = json.loads(prompt_vault_path.read_text(encoding="utf-8")) if prompt_vault_path.exists() else {}
    vault_by_id = {item["shot_id"]: item for item in vault.get("shots", [])}

    entries = []
    summary = {}
    for shot in shots:
        vault_item = vault_by_id.get(shot["shot_id"], {})
        modality = vault_item.get("modality", "CHARACTER_PERFORMANCE")
        anchor_type = vault_item.get("anchor_type", "character")
        decision = classify(shot, modality, anchor_type)
        source = float(decision["source_duration"])
        target = round(float(shot["duration"]), 3)
        strategy = decision["strategy"]
        summary[strategy] = summary.get(strategy, 0) + 1
        entries.append({
            "shot_id": shot["shot_id"],
            "strategy": strategy,
            "renderer": decision["renderer"],
            "composition_mode": decision["composition_mode"],
            "template": decision["template"],
            "target_duration": target,
            "source_duration": source,
            "trim_out": round(max(0.0, source - target), 3),
            "asset_requirements": decision["asset_requirements"],
            "motion_preset": decision["motion_preset"],
            "reason": decision["reason"],
            "production_status": "planned",
        })

    output = {
        "schema_version": 1,
        "project": args.project,
        "timeline_source": shot_plan_path.name,
        "rules": {
            "timeline_is_master": True,
            "flow_duration_buckets_seconds": list(FLOW_BUCKETS),
            "short_beat_threshold_seconds": 2,
        },
        "summary": summary,
        "shots": entries,
    }
    output_path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {output_path} with {len(entries)} planned shots: {summary}")


if __name__ == "__main__":
    main()
