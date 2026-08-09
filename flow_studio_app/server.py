#!/usr/bin/env python3
"""
Flow Studio - Node Canvas Server for AI Video Production.
Serves the Canvas Web UI, manages 54 Shot Nodes, handles video drag-and-drop uploads,
extracts last-frame anchors automatically with ffmpeg, and renders preview/final timelines.
"""
import base64
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PROD_DIR = ROOT_DIR / "restart-market-research" / "production" / "ocean_friend_vi"
CLIPS_DIR = PROD_DIR / "clips"
ASSETS_DIR = PROD_DIR / "assets"
JSON_FILE = PROD_DIR / "shot_plan_stage4_rich.json"
EXECUTION_PLAN_FILE = PROD_DIR / "execution_plan.json"
AUDIO_FILE = PROD_DIR / "narration_vi_v2_cot_with_music_15pct.mp3"
SRT_FILE = PROD_DIR / "captions_vi.srt"
REMOTION_ENGINE_DIR = ROOT_DIR / "restart-market-research" / "atlas-motion-engine"
REMOTION_RENDER_DIR = PROD_DIR / "renders" / "remotion"
REMOTION_PROPS_DIR = PROD_DIR / "renders" / "props"
GENERATED_ASSETS_DIR = ASSETS_DIR / "generated"
FLUX_ASSET_SCRIPT = ROOT_DIR / "restart-market-research" / "generate_flux_asset.py"
CHROMA_KEY_SCRIPT = Path("/home/cuongdev/.codex/skills/.system/imagegen/scripts/remove_chroma_key.py")
STATIC_DIR = Path(__file__).resolve().parent

CLIPS_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
REMOTION_RENDER_DIR.mkdir(parents=True, exist_ok=True)
REMOTION_PROPS_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

PORT = int(os.environ.get("FLOW_STUDIO_PORT", "8080"))

STRATEGY_SPECS = {
    "flow_video": {
        "renderer": "Google Flow",
        "template": "reference_guided_video",
        "asset_requirements": ["reference_anchor"],
        "motion_preset": "cinematic_motion",
        "reason": "Cảnh môi trường hoặc wildlife hưởng lợi từ chuyển động sinh tự nhiên.",
    },
    "remotion_composition": {
        "renderer": "Remotion",
    },
}
REMOTION_MODE_SPECS = {
    "2p5d_broll": {
        "template": "layered_broll",
        "asset_requirements": ["editorial_plate", "cutout_layer"],
        "motion_preset": "character_parallax",
        "reason": "Layer composition giữ nhân vật, asset và continuity ổn định.",
    },
    "infographic": {
        "template": "editorial_graphic",
        "asset_requirements": ["editorial_plate", "hud_graphic"],
        "motion_preset": "kinetic_infographic",
        "reason": "Composition xác định giữ số liệu, typography và timing chính xác.",
    },
    "still_motion": {
        "template": "hud_impact",
        "asset_requirements": ["editorial_plate", "hud_graphic"],
        "motion_preset": "impact_hold",
        "reason": "Beat ngắn dùng motion từng frame, không gọi model video.",
    },
}
FLOW_BUCKETS = (4, 6, 8, 10)


def extract_last_frame(video_path: Path, output_image_path: Path):
    """Extract the very last frame of a video clip to use as the next shot's continuity anchor."""
    try:
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-sseof",
            "-0.1",
            "-i",
            str(video_path),
            "-update",
            "1",
            "-q:v",
            "2",
            "-y",
            str(output_image_path),
        ]
        subprocess.run(cmd, check=True)
    except Exception as e:
        print(f"[!] Error extracting last frame for {video_path}: {e}", file=sys.stderr)


def flow_source_duration(target_duration: float) -> float:
    for duration in FLOW_BUCKETS:
        if target_duration <= duration:
            return float(duration)
    return float(FLOW_BUCKETS[-1])


def execution_entry(strategy: str, target_duration: float, composition_mode: str | None = None) -> dict:
    spec = STRATEGY_SPECS[strategy]
    source_duration = flow_source_duration(target_duration) if strategy == "flow_video" else target_duration
    if strategy != "remotion_composition":
        composition_mode = None
    elif composition_mode not in {"2p5d_broll", "infographic", "still_motion"}:
        composition_mode = "infographic"
    if strategy == "remotion_composition":
        spec = {**spec, **REMOTION_MODE_SPECS[composition_mode]}
    return {
        "strategy": strategy,
        "renderer": spec["renderer"],
        "composition_mode": composition_mode,
        "template": spec["template"],
        "target_duration": round(target_duration, 3),
        "source_duration": round(source_duration, 3),
        "trim_out": round(max(0.0, source_duration - target_duration), 3),
        "asset_requirements": spec["asset_requirements"],
        "motion_preset": spec["motion_preset"],
        "reason": spec["reason"],
        "production_status": "planned",
    }


def load_execution_plan(shots: list[dict]) -> dict:
    """Read the editable plan and safely fill any newly-added shots."""
    if EXECUTION_PLAN_FILE.exists():
        try:
            plan = json.loads(EXECUTION_PLAN_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            plan = {}
    else:
        plan = {}

    entries_by_id = {entry.get("shot_id"): entry for entry in plan.get("shots", [])}
    entries = []
    for shot in shots:
        shot_id = shot["shot_id"]
        entry = entries_by_id.get(shot_id)
        if not entry:
            entry = {"shot_id": shot_id, **execution_entry("flow_video", float(shot["duration"]))}
        entries.append(entry)

    plan["schema_version"] = 1
    plan["project"] = "ocean_friend_vi"
    plan["timeline_source"] = JSON_FILE.name
    plan["rules"] = {
        "timeline_is_master": True,
        "flow_duration_buckets_seconds": list(FLOW_BUCKETS),
        "short_beat_threshold_seconds": 2,
    }
    plan["shots"] = entries
    plan["summary"] = {
        strategy: sum(1 for entry in entries if entry.get("strategy") == strategy)
        for strategy in STRATEGY_SPECS
    }
    return plan


def save_execution_plan(plan: dict) -> None:
    EXECUTION_PLAN_FILE.write_text(
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def relative_asset_url(asset_path: Path) -> str:
    """Return a browser URL for an asset that remains inside the production assets directory."""
    return "/api/assets/" + asset_path.relative_to(ASSETS_DIR).as_posix()


def next_generated_asset_path(asset_name: str) -> Path:
    """Do not overwrite a generated asset: each retry becomes a traceable revision."""
    for revision in range(1, 100):
        candidate = GENERATED_ASSETS_DIR / f"{asset_name}_v{revision:02d}.png"
        if not candidate.exists():
            return candidate
    raise RuntimeError(f"Too many generated revisions for {asset_name}")


def remotion_plate_prompt(shot: dict, execution: dict) -> str:
    """Create a text-free visual plate. Remotion owns all readable copy and metrics."""
    if execution.get("composition_mode") == "2p5d_broll":
        return (
            "Premium stylized 3D animated ocean environment plate, made to match a friendly vinyl-figurine documentary. "
            "Remote open Pacific at waterline height, deep blue rolling swells, subtle sea foam in foreground, "
            "empty horizon, soft natural daylight, cinematic depth, and completely open water in the left foreground "
            "for a separate composited character layer. This is background only: absolutely no people, no human shapes, "
            "no characters, no boats, no animals, no lifebuoys, no floating objects, no text, no labels, no letters, "
            "no numbers, no logos, no watermark. Wide 16:9 composition."
        )
    return (
        "Premium editorial cartographic background for a Vietnamese ocean survival documentary. "
        "Satellite-style bathymetric map of the remote South Pacific centered on Point Nemo, "
        "deep cobalt water, subtle cyan depth contours, sparse isolated island specks near the horizon, "
        "restrained scientific atlas texture, clean negative space for data overlay, cinematic cool lighting. "
        "No people, no boats, no animals, no text, no labels, no letters, no numbers, no logos, no watermark. "
        "Wide 16:9 composition. Scene brief: "
        f"{shot['visual_action']}"
    )


def latest_character_cutout() -> Path | None:
    cutouts = sorted(GENERATED_ASSETS_DIR.glob("character_friend_cutout_v*.png"))
    return cutouts[-1] if cutouts else None


def generate_character_cutout() -> Path:
    """Create one reusable alpha character layer from the approved character anchor."""
    existing = latest_character_cutout()
    if existing:
        return existing
    if not CHROMA_KEY_SCRIPT.is_file():
        raise RuntimeError("Character cutout helper is not installed")

    keyed_path = next_generated_asset_path("character_friend_cutout_key")
    cutout_path = next_generated_asset_path("character_friend_cutout")
    prompt = (
        "Use the supplied character reference as identity and art-direction reference. Create only the same fictional "
        "stylized 3D young man with brown hair and round glasses, seated naturally inside the same orange marine lifebuoy, "
        "full body visible, three-quarter front view, centered with generous padding. "
        "Place him on a perfectly flat solid #ff00ff chroma-key background for background removal. "
        "The background must be one uniform color with no shadows, gradients, texture, water, horizon, floor or reflections. "
        "Do not use #ff00ff in the character or lifebuoy. No text, no labels, no logos, no watermark."
    )
    subprocess.run(
        [
            sys.executable, str(FLUX_ASSET_SCRIPT), "--prompt", prompt,
            "--output", str(keyed_path), "--aspect-ratio", "1:1",
            "--reference", str(ASSETS_DIR / "character_friend_anchor.jpg"),
        ],
        capture_output=True, text=True, check=True, timeout=240,
    )
    subprocess.run(
        [
            sys.executable, str(CHROMA_KEY_SCRIPT), "--input", str(keyed_path), "--out", str(cutout_path),
            "--auto-key", "border", "--soft-matte", "--transparent-threshold", "12",
            "--opaque-threshold", "220", "--despill",
        ],
        capture_output=True, text=True, check=True, timeout=120,
    )
    return cutout_path


def image_data_url(image_path: Path) -> str | None:
    """Embed render inputs so the one-threaded studio server never blocks Remotion asset loads."""
    if not image_path.is_file():
        return None
    suffix = image_path.suffix.lower()
    media_type = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}.get(suffix)
    if not media_type:
        return None
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{media_type};base64,{encoded}"


def infer_motion_plan(shot: dict, execution: dict) -> dict:
    """Map language-level action cues to the global, domain-neutral choreography vocabulary."""
    existing = execution.get("motion_plan")
    if existing and existing.get("schemaVersion") == 1:
        return existing
    text = " ".join([
        str(shot.get("voice_text", "")),
        str(shot.get("visual_action", "")),
        str(shot.get("camera_motion", "")),
    ]).lower()
    mode = execution.get("composition_mode")
    if mode == "2p5d_broll":
        if any(token in text for token in ("rơi", "roi", "fall", "drop", "descend", "plunge", "impact")):
            preset = "subject_fall_impact"
            beats = [
                {"at": 0.0, "action": "enter_from_top"},
                {"at": 0.62, "action": "impact"},
                {"at": 1.1, "action": "settle_to_idle"},
            ]
            camera = "tilt_down_then_settle"
            effects = ["impact_shake", "foreground_splash"]
        elif any(token in text for token in ("nổi", "noi", "float", "drift", "trôi", "troi")):
            preset = "subject_float_idle"
            beats = [{"at": 0.0, "action": "settle_to_idle"}]
            camera = "ambient_drift"
            effects = ["foreground_motion"]
        elif any(token in text for token in ("giật", "giat", "reaction", "surprise", "shiver", "cold", "lạnh")):
            preset = "subject_reaction_punch"
            beats = [{"at": 0.0, "action": "punch_in"}, {"at": 0.42, "action": "hold_reaction"}]
            camera = "reaction_punch_in"
            effects = ["micro_shake"]
        else:
            preset = "subject_enter_lateral"
            beats = [{"at": 0.0, "action": "enter"}, {"at": 0.72, "action": "settle"}]
            camera = "lateral_track"
            effects = ["foreground_motion"]
    elif mode == "infographic":
        if any(token in text for token in ("scale", "axis", "vertical", "horizontal", "pivot")):
            preset, camera = "reveal_scale_pivot", "tilt_up"
        elif any(token in text for token in ("thermal", "heat", "temperature", "nhiệt", "nhiem")):
            preset, camera = "reveal_thermal_drain", "push_in"
        elif any(token in text for token in ("medical", "brain", "core", "mạch", "medical")):
            preset, camera = "reveal_medical_alert", "push_in"
        elif any(token in text for token in ("bar", "compare", "ratio", "gấp")) or re.search(r"\d+(?:\.\d+)?x\b", text):
            preset, camera = "reveal_bar_compare", "static_lock"
        else:
            preset, camera = "reveal_radial_expand", "static_lock"
        beats = [{"at": 0.0, "action": "reveal"}, {"at": 0.82, "action": "lock"}]
        effects = ["data_pulse"]
    else:
        if any(token in text for token in ("warning", "alert", "nhầm", "reality", "enemy")):
            preset = "impact_flash"
            effects = ["flash", "impact_shake"]
        elif any(token in text for token in ("reveal", "formula", "appears", "hiện")):
            preset = "impact_text_reveal"
            effects = ["text_wipe"]
        else:
            preset = "impact_hold"
            effects = ["impact_shake"]
        camera = "punch_in"
        beats = [{"at": 0.0, "action": "impact"}, {"at": 0.35, "action": "hold"}]
    return {
        "schemaVersion": 1,
        "preset": preset,
        "subject": "primary_subject",
        "camera": camera,
        "layerMotion": "parallax_settle" if mode == "2p5d_broll" else "kinetic_reveal",
        "effects": effects,
        "beats": beats,
    }


class FlowStudioHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/project":
            self.handle_get_project()
        elif path.startswith("/api/clips/"):
            clip_name = path[len("/api/clips/"):]
            self.serve_file(CLIPS_DIR / clip_name)
        elif path.startswith("/api/assets/"):
            asset_name = path[len("/api/assets/"):]
            asset_path = (ASSETS_DIR / asset_name).resolve()
            if ASSETS_DIR.resolve() not in asset_path.parents:
                self.send_error(400, "Invalid asset path")
                return
            self.serve_file(asset_path)
        elif path.startswith("/api/renders/remotion/"):
            render_name = Path(path[len("/api/renders/remotion/"):]).name
            self.serve_file(REMOTION_RENDER_DIR / render_name)
        elif path == "/api/audio":
            self.serve_file(AUDIO_FILE)
        elif path == "/api/captions":
            self.serve_file(SRT_FILE)
        elif path == "/api/final-video":
            final_mp4 = PROD_DIR / "final_assembled_video.mp4"
            self.serve_file(final_mp4)
        elif path == "/api/download-status":
            self.handle_download_status()
        else:
            super().do_GET()

    def handle_download_status(self):
        comfy_root = Path("/home/cuongdev/Documents/ComfyUI")
        text_dir = comfy_root / "models" / "text_encoders"
        diff_dir = comfy_root / "models" / "diffusion_models"
        vae_dir = comfy_root / "models" / "vae"

        vae_ok = (vae_dir / "wan_2.1_vae.safetensors").exists()
        t5_ok = (text_dir / "umt5_xxl_fp8_e4m3fn_scaled.safetensors").exists()
        diff_ok = (diff_dir / "wan2.1-i2v-14b-720p-Q4_K_M.gguf").exists()

        def get_dir_size(p):
            total = 0
            if p.exists():
                for f in p.rglob("*"):
                    if f.is_file() and not f.name.endswith(".lock") and not f.name.endswith(".metadata"):
                        total += f.stat().st_size
            return total

        vae_bytes = (vae_dir / "wan_2.1_vae.safetensors").stat().st_size if vae_ok else 0
        t5_cache = get_dir_size(text_dir / ".cache") + get_dir_size(text_dir / "split_files")
        diff_cache = get_dir_size(diff_dir / ".cache")

        current_step = "🎉 Wan2.1-14B Sẵn sàng (100%)"
        if not vae_ok:
            current_step = "Đang tải: Wan 3D VAE (0.8 GB)"
        elif not t5_ok:
            current_step = "Đang tải: UMT5-XXL FP8 Text Encoder (4.8 GB)"
        elif not diff_ok:
            current_step = "Đang tải: Wan2.1-14B I2V GGUF (8.9 GB)"

        total_target_bytes = (0.25 + 4.8 + 8.9) * 1024 * 1024 * 1024
        downloaded_bytes = vae_bytes + t5_cache + diff_cache
        pct = 100.0 if (vae_ok and t5_ok and diff_ok) else min(100.0, round((downloaded_bytes / max(1, total_target_bytes)) * 100, 1))

        res = {
            "is_active": not (vae_ok and t5_ok and diff_ok),
            "current_step": current_step,
            "pct": pct,
            "downloaded_mb": round(downloaded_bytes / (1024 * 1024), 1),
            "total_mb": round(total_target_bytes / (1024 * 1024), 1),
            "vae_ok": vae_ok,
            "t5_ok": t5_ok,
            "diff_ok": diff_ok
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(res).encode("utf-8"))



    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/upload":
            self.handle_video_upload()
        elif path == "/api/render-final":
            self.handle_render_final()
        elif path == "/api/execution-plan":
            self.handle_update_execution_plan()
        elif path == "/api/generate-remotion-asset":
            self.handle_generate_remotion_asset()
        elif path == "/api/render-remotion":
            self.handle_render_remotion()
        elif path == "/api/promote-remotion":
            self.handle_promote_remotion()
        else:
            self.send_error(404, "Not Found")

    def handle_get_project(self):
        if not JSON_FILE.exists():
            self.send_error(500, "shot_plan_stage4_rich.json not found")
            return

        data = json.loads(JSON_FILE.read_text(encoding="utf-8"))
        shots = data.get("shots", [])
        execution_plan = load_execution_plan(shots)
        execution_by_id = {entry["shot_id"]: entry for entry in execution_plan["shots"]}

        # Load hardened 5-modality prompt vault if available
        vault_json_file = PROD_DIR / "STAGE_6_PROMPT_VAULT.json"
        vault_map = {}
        if vault_json_file.exists():
            try:
                v_data = json.loads(vault_json_file.read_text(encoding="utf-8"))
                for v_shot in v_data.get("shots", []):
                    vault_map[v_shot["shot_id"]] = v_shot
            except Exception:
                pass

        # Check existing clip files and last frames
        total_completed = 0
        enriched_shots = []
        for s in shots:
            sid = s["shot_id"]
            num_str = sid.split("_")[-1]
            clip_filename = f"shot_{num_str}.mp4"
            clip_path = CLIPS_DIR / clip_filename
            last_frame_name = f"shot_{num_str}_last_frame.jpg"
            last_frame_path = CLIPS_DIR / last_frame_name

            has_clip = clip_path.exists()
            render_candidate_path = REMOTION_RENDER_DIR / f"{sid}.mp4"
            if has_clip:
                total_completed += 1
                if not last_frame_path.exists():
                    extract_last_frame(clip_path, last_frame_path)

            v_info = vault_map.get(sid, {})
            item = dict(s)
            item["execution"] = execution_by_id[sid]
            item["strategy"] = item["execution"]["strategy"]
            item["motion_plan"] = infer_motion_plan(s, item["execution"])
            base_plate = next(
                (
                    asset for asset in item["execution"].get("assets", [])
                    if asset.get("role") == "base_plate"
                ),
                None,
            )
            item["base_plate_url"] = (
                relative_asset_url(ASSETS_DIR / base_plate["filename"])
                if base_plate and (ASSETS_DIR / base_plate["filename"]).is_file()
                else None
            )
            item["clip_url"] = f"/api/clips/{clip_filename}" if has_clip else None
            item["render_candidate_url"] = (
                f"/api/renders/remotion/{render_candidate_path.name}" if render_candidate_path.exists() else None
            )
            item["last_frame_url"] = f"/api/clips/{last_frame_name}" if last_frame_path.exists() else None
            item["status"] = "completed" if has_clip else "pending"
            item["modality"] = v_info.get("modality", "CHARACTER_PERFORMANCE")
            item["anchor_type"] = v_info.get("anchor_type", "character")
            item["flow_prompt"] = v_info.get("director_prompt", (
                f"Cinematic 3D animation, {s['visual_action']}, camera motion: {s['camera_motion']}, 8k, 16:9"
            ))
            enriched_shots.append(item)





        # Check Final Master MP4 video if exists
        final_mp4 = PROD_DIR / "final_assembled_video.mp4"
        final_video_meta = None
        if final_mp4.exists():
            try:
                cmd = [
                    "ffprobe", "-v", "error",
                    "-show_entries", "format=duration,size",
                    "-show_entries", "stream=width,height,codec_name,r_frame_rate",
                    "-of", "json", str(final_mp4)
                ]
                p_res = subprocess.run(cmd, capture_output=True, text=True)
                ff_data = json.loads(p_res.stdout)
                v_stream = next((s for s in ff_data.get("streams", []) if s.get("width")), {})
                fmt = ff_data.get("format", {})
                w = int(v_stream.get("width", 720))
                h = int(v_stream.get("height", 1280))
                final_video_meta = {
                    "exists": True,
                    "url": "/api/final-video",
                    "width": w,
                    "height": h,
                    "aspect_ratio": "vertical" if h > w else "horizontal",
                    "duration": float(fmt.get("duration", 0)),
                    "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
                    "filename": final_mp4.name
                }
            except Exception as e:
                print(f"[!] Error probing final mp4: {e}")

        response = {
            "project_name": "ocean_friend_vi",
            "title": "Ocean Friend VI (Point Nemo Survival)",
            "total_duration": data.get("total_duration", 224.11),
            "total_shots": len(enriched_shots),
            "completed_shots": total_completed,
            "progress_pct": round((total_completed / max(1, len(enriched_shots))) * 100, 1),
            "execution_summary": execution_plan["summary"],
            "audio_url": "/api/audio",
            "captions_url": "/api/captions",
            "final_video": final_video_meta,
            "anchors": {
                "character": "/api/assets/character_friend_anchor.jpg" if (ASSETS_DIR / "character_friend_anchor.jpg").exists() else None,
                "shark": "/api/assets/oceanic_whitetip_shark_anchor.jpg" if (ASSETS_DIR / "oceanic_whitetip_shark_anchor.jpg").exists() else None,
            },
            "shots": enriched_shots,
        }


        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False, indent=2).encode("utf-8"))

    def handle_update_execution_plan(self):
        """Persist a deliberate renderer choice for one shot."""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0 or content_length > 65536:
            self.send_error(400, "Invalid request body")
            return
        try:
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
            shot_id = payload["shot_id"]
            strategy = payload["strategy"]
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError):
            self.send_error(400, "Expected shot_id and strategy JSON fields")
            return

        composition_mode = payload.get("composition_mode")
        if strategy not in STRATEGY_SPECS or not re.fullmatch(r"SHOT_\d{2}", shot_id):
            self.send_error(400, "Invalid shot_id or strategy")
            return
        if composition_mode is not None and composition_mode not in {"2p5d_broll", "infographic", "still_motion"}:
            self.send_error(400, "Invalid composition_mode")
            return

        shots = json.loads(JSON_FILE.read_text(encoding="utf-8")).get("shots", [])
        duration_by_id = {shot["shot_id"]: float(shot["duration"]) for shot in shots}
        if shot_id not in duration_by_id:
            self.send_error(404, "Shot not found")
            return

        plan = load_execution_plan(shots)
        for index, entry in enumerate(plan["shots"]):
            if entry["shot_id"] == shot_id:
                selected_mode = composition_mode if strategy == "remotion_composition" else None
                if entry.get("strategy") == strategy and entry.get("composition_mode") == selected_mode:
                    break
                prior_status = entry.get("production_status", "planned")
                plan["shots"][index] = {
                    "shot_id": shot_id,
                    **execution_entry(strategy, duration_by_id[shot_id], selected_mode),
                    "production_status": prior_status,
                }
                break
        plan["summary"] = {
            name: sum(1 for entry in plan["shots"] if entry.get("strategy") == name)
            for name in STRATEGY_SPECS
        }
        save_execution_plan(plan)

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"success": True, "shot_id": shot_id, "strategy": strategy, "composition_mode": composition_mode}).encode("utf-8"))

    def read_json_payload(self) -> dict | None:
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0 or content_length > 65536:
            self.send_error(400, "Invalid request body")
            return None
        try:
            return json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_error(400, "Invalid JSON request body")
            return None

    def handle_render_remotion(self):
        payload = self.read_json_payload()
        if not payload:
            return
        shot_id = payload.get("shot_id", "")
        if not re.fullmatch(r"SHOT_\d{2}", shot_id):
            self.send_error(400, "Invalid shot_id")
            return

        shots = json.loads(JSON_FILE.read_text(encoding="utf-8")).get("shots", [])
        shot_by_id = {shot["shot_id"]: shot for shot in shots}
        execution_plan = load_execution_plan(shots)
        execution_by_id = {entry["shot_id"]: entry for entry in execution_plan["shots"]}
        shot = shot_by_id.get(shot_id)
        execution = execution_by_id.get(shot_id)
        if not shot or not execution:
            self.send_error(404, "Shot not found")
            return
        if execution["strategy"] != "remotion_composition":
            self.send_error(409, "Only remotion_composition shots can render through this endpoint")
            return
        if not REMOTION_ENGINE_DIR.exists():
            self.send_error(500, "Remotion engine is not installed")
            return

        target_duration = float(execution["target_duration"])
        fps = 30
        frames = max(1, round(target_duration * fps))
        motion_plan = infer_motion_plan(shot, execution)
        execution["motion_plan"] = motion_plan
        for entry in execution_plan["shots"]:
            if entry["shot_id"] == shot_id:
                entry["motion_plan"] = motion_plan
                break
        save_execution_plan(execution_plan)
        base_plate = next(
            (asset for asset in execution.get("assets", []) if asset.get("role") == "base_plate"),
            None,
        )
        character_cutout = next(
            (asset for asset in execution.get("assets", []) if asset.get("role") == "character_cutout"),
            None,
        )
        plate_url = None
        if base_plate:
            plate_path = ASSETS_DIR / base_plate["filename"]
            if plate_path.is_file():
                plate_url = image_data_url(plate_path)
        character_url = image_data_url(ASSETS_DIR / "character_friend_anchor.jpg")
        if character_cutout:
            cutout_path = ASSETS_DIR / character_cutout["filename"]
            if cutout_path.is_file():
                character_url = image_data_url(cutout_path)
        props = {
            "shotId": shot_id,
            "mode": execution["composition_mode"],
            "voiceText": shot["voice_text"],
            "visualAction": shot["visual_action"],
            "hudGraphic": shot["hud_graphic"],
            "targetDuration": frames / fps,
            "characterUrl": character_url,
            "sharkUrl": image_data_url(ASSETS_DIR / "oceanic_whitetip_shark_anchor.jpg"),
            "plateUrl": plate_url,
            "motionPlan": motion_plan,
        }
        props_path = REMOTION_PROPS_DIR / f"{shot_id}.json"
        output_path = REMOTION_RENDER_DIR / f"{shot_id}.mp4"
        props_path.write_text(json.dumps(props, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        command = [
            "npx", "remotion", "render", "src/index.ts", "OceanShot", str(output_path),
            "--props", str(props_path), "--frames", f"0-{frames - 1}", "--overwrite", "--log=error",
        ]
        try:
            result = subprocess.run(
                command, cwd=REMOTION_ENGINE_DIR, capture_output=True, text=True, check=True, timeout=900
            )
            for entry in execution_plan["shots"]:
                if entry["shot_id"] == shot_id:
                    entry["production_status"] = "candidate_ready"
                    break
            save_execution_plan(execution_plan)
            response = {
                "success": True,
                "shot_id": shot_id,
                "candidate_url": f"/api/renders/remotion/{output_path.name}",
                "duration": frames / fps,
                "stdout": result.stdout[-1000:],
            }
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, RuntimeError) as error:
            details = getattr(error, "stderr", "") or str(error)
            response = {"success": False, "shot_id": shot_id, "error": details[-2000:]}

        self.send_response(200 if response["success"] else 500)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode("utf-8"))

    def handle_generate_remotion_asset(self):
        """Generate a still base plate, then attach it to the selected Remotion shot."""
        payload = self.read_json_payload()
        if not payload:
            return
        shot_id = payload.get("shot_id", "")
        if not re.fullmatch(r"SHOT_\d{2}", shot_id):
            self.send_error(400, "Invalid shot_id")
            return

        shots = json.loads(JSON_FILE.read_text(encoding="utf-8")).get("shots", [])
        shot_by_id = {shot["shot_id"]: shot for shot in shots}
        plan = load_execution_plan(shots)
        shot = shot_by_id.get(shot_id)
        entry = next((entry for entry in plan["shots"] if entry["shot_id"] == shot_id), None)
        if not shot or not entry:
            self.send_error(404, "Shot not found")
            return
        if entry.get("strategy") != "remotion_composition":
            self.send_error(409, "Base plates are only generated for remotion_composition shots")
            return
        if not FLUX_ASSET_SCRIPT.is_file():
            self.send_error(500, "OpenRouter image generator is not installed")
            return

        output_path = next_generated_asset_path(f"{shot_id}_base_plate")
        command = [
            sys.executable,
            str(FLUX_ASSET_SCRIPT),
            "--prompt", remotion_plate_prompt(shot, entry),
            "--output", str(output_path),
            "--aspect-ratio", "16:9",
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True, timeout=240)
            character_cutout_path = None
            if entry.get("composition_mode") == "2p5d_broll":
                character_cutout_path = generate_character_cutout()
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            details = getattr(error, "stderr", "") or str(error)
            response = {"success": False, "shot_id": shot_id, "error": details[-2000:]}
        else:
            assets = [asset for asset in entry.get("assets", []) if asset.get("role") != "base_plate"]
            assets.append({
                "role": "base_plate",
                "filename": output_path.relative_to(ASSETS_DIR).as_posix(),
                "generator": "openrouter/black-forest-labs/flux.2-klein-4b",
            })
            if character_cutout_path:
                assets = [asset for asset in assets if asset.get("role") != "character_cutout"]
                assets.append({
                    "role": "character_cutout",
                    "filename": character_cutout_path.relative_to(ASSETS_DIR).as_posix(),
                    "generator": "openrouter/black-forest-labs/flux.2-klein-4b + chroma-key alpha",
                })
            entry["assets"] = assets
            entry["production_status"] = "asset_ready"
            save_execution_plan(plan)
            response = {
                "success": True,
                "shot_id": shot_id,
                "base_plate_url": relative_asset_url(output_path),
                "stdout": result.stdout[-1000:],
            }

        self.send_response(200 if response["success"] else 500)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode("utf-8"))

    def handle_promote_remotion(self):
        payload = self.read_json_payload()
        if not payload:
            return
        shot_id = payload.get("shot_id", "")
        if not re.fullmatch(r"SHOT_\d{2}", shot_id):
            self.send_error(400, "Invalid shot_id")
            return

        candidate_path = REMOTION_RENDER_DIR / f"{shot_id}.mp4"
        if not candidate_path.exists():
            self.send_error(404, "Remotion candidate not found")
            return
        shot_number = shot_id.split("_")[-1]
        target_path = CLIPS_DIR / f"shot_{shot_number}.mp4"
        if target_path.exists():
            history_dir = CLIPS_DIR / "history"
            history_dir.mkdir(exist_ok=True)
            shutil.copy2(target_path, history_dir / f"shot_{shot_number}_before_remotion.mp4")
        shutil.copy2(candidate_path, target_path)
        extract_last_frame(target_path, CLIPS_DIR / f"shot_{shot_number}_last_frame.jpg")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"success": True, "shot_id": shot_id}).encode("utf-8"))

    def handle_video_upload(self):
        """Receive video binary data with query param ?shot_id=SHOT_XX"""
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        shot_id = params.get("shot_id", [""])[0]

        if not shot_id:
            self.send_error(400, "Missing shot_id parameter")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0:
            self.send_error(400, "Empty payload")
            return

        file_bytes = self.rfile.read(content_length)
        num_str = shot_id.split("_")[-1]
        clip_path = CLIPS_DIR / f"shot_{num_str}.mp4"
        clip_path.write_bytes(file_bytes)

        # Extract last frame immediately
        last_frame_path = CLIPS_DIR / f"shot_{num_str}_last_frame.jpg"
        extract_last_frame(clip_path, last_frame_path)

        res = {
            "success": True,
            "shot_id": shot_id,
            "clip_url": f"/api/clips/{clip_path.name}",
            "last_frame_url": f"/api/clips/{last_frame_path.name}" if last_frame_path.exists() else None,
        }
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(res).encode("utf-8"))

    def handle_render_final(self):
        """Stitch all available clips in numerical order against Master Audio & Subtitles."""
        clips = sorted(list(CLIPS_DIR.glob("shot_*.mp4")), key=lambda p: int(re.search(r'\d+', p.name).group()))
        if not clips:
            self.send_error(400, "No clips available to render")
            return

        output_video = PROD_DIR / "final_assembled_video.mp4"
        concat_list = PROD_DIR / "concat_list.txt"
        lines = [f"file '{c.resolve()}'" for c in clips]
        concat_list.write_text("\n".join(lines), encoding="utf-8")

        # FFmpeg concatenation with master audio overlay
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-i",
            str(AUDIO_FILE),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-y",
            str(output_video),
        ]
        try:
            subprocess.run(cmd, check=True)
            res = {"success": True, "output_path": str(output_video.name), "total_clips": len(clips)}
        except Exception as e:
            res = {"success": False, "error": str(e)}

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(res).encode("utf-8"))

    def serve_file(self, file_path: Path):
        if not file_path.exists():
            self.send_error(404, "File Not Found")
            return

        content_type = "application/octet-stream"
        if file_path.suffix == ".mp4":
            content_type = "video/mp4"
        elif file_path.suffix in [".jpg", ".jpeg"]:
            content_type = "image/jpeg"
        elif file_path.suffix == ".png":
            content_type = "image/png"
        elif file_path.suffix == ".mp3":
            content_type = "audio/mpeg"
        elif file_path.suffix == ".srt":
            content_type = "text/plain; charset=utf-8"

        try:
            data = file_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass


class ThreadingHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def run_server():
    ThreadingHTTPServer.allow_reuse_address = True
    with ThreadingHTTPServer(("0.0.0.0", PORT), FlowStudioHandler) as httpd:
        print(f"\n==================================================")
        print(f"🚀 FLOW STUDIO NODE CANVAS IS LIVE (MULTI-THREADED)!")
        print(f"👉 Local Access URL: http://localhost:{PORT}")
        print(f"👉 LAN Access URL:   http://127.0.0.1:{PORT}")
        print(f"==================================================\n")
        httpd.serve_forever()


if __name__ == "__main__":
    run_server()
