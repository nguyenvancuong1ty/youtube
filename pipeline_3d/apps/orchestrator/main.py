"""Command-line orchestration for the deterministic cinematic pipeline."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from engine.schemas.timeline import TimelineValidationError, load_timeline
from workers.blender.worker import render_shot

ROOT = Path(__file__).resolve().parents[2]


def resolve_path(value: str, base: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base / path).resolve()


def timeline_path(value: str) -> Path:
    return resolve_path(value, ROOT)


def project_paths(project: str) -> tuple[Path, Path]:
    return ROOT / "scenes" / project, ROOT / "renders" / project


def command_validate(args: argparse.Namespace) -> int:
    timeline = load_timeline(timeline_path(args.timeline))
    print(f"Valid: {timeline.project} ({len(timeline.shots)} shots, {timeline.fps} fps, {timeline.resolution[0]}x{timeline.resolution[1]})")
    for shot in timeline.shots:
        print(f"  {shot.id}: {shot.start:.3f}-{shot.end:.3f}s {shot.environment} {shot.camera.preset}")
    return 0


def command_render(args: argparse.Namespace) -> int:
    timeline = load_timeline(timeline_path(args.timeline))
    blender = shutil.which(args.blender) or args.blender
    if not Path(blender).exists() and shutil.which(args.blender) is None:
        raise FileNotFoundError(f"Blender executable not found: {args.blender}")
    scene_dir, render_dir = project_paths(timeline.project)
    output_dir = render_dir / "shots"
    wanted = set(args.shots) if args.shots else None
    selected = [shot for shot in timeline.shots if wanted is None or shot.id in wanted]
    if wanted and len(selected) != len(wanted):
        known = {shot.id for shot in timeline.shots}
        unknown = sorted(wanted - known)
        raise ValueError(f"unknown shot IDs: {', '.join(unknown)}")
    for shot in selected:
        target = output_dir / f"{shot.id}.mp4"
        if target.exists() and not args.force:
            print(f"Skipping existing {target.name}; use --force to rerender.")
            continue
        render_shot(blender, timeline, shot, scene_dir, output_dir, preview=args.preview)
    return 0


def command_assemble(args: argparse.Namespace) -> int:
    timeline = load_timeline(timeline_path(args.timeline))
    ffmpeg = shutil.which(args.ffmpeg) or args.ffmpeg
    if not Path(ffmpeg).exists() and shutil.which(args.ffmpeg) is None:
        raise FileNotFoundError(f"FFmpeg executable not found: {args.ffmpeg}")
    _, render_dir = project_paths(timeline.project)
    shots_dir = render_dir / "shots"
    clips = [shots_dir / f"{shot.id}.mp4" for shot in timeline.shots]
    missing = [str(clip) for clip in clips if not clip.exists()]
    if missing:
        raise FileNotFoundError("cannot assemble; missing shot clips:\n" + "\n".join(missing))
    concat_file = render_dir / "concat.txt"
    concat_file.parent.mkdir(parents=True, exist_ok=True)
    concat_file.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clips), encoding="utf-8")
    output = render_dir / "final.mp4"
    command = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file)]
    if timeline.audio:
        audio = resolve_path(timeline.audio, ROOT)
        if not audio.exists():
            raise FileNotFoundError(f"timeline audio does not exist: {audio}")
        command.extend(["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-c:a", "aac", "-shortest"])
    else:
        command.extend(["-c", "copy"])
    command.append(str(output))
    print(f"Assembling {output.name}: {' '.join(command)}")
    subprocess.run(command, check=True)
    if not output.exists() or output.stat().st_size == 0:
        raise RuntimeError(f"FFmpeg finished without creating {output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cinematic", description="Deterministic Blender video pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate", help="validate a production timeline")
    validate.add_argument("--timeline", required=True)
    validate.set_defaults(handler=command_validate)
    render = subparsers.add_parser("render", help="build and render shots through Blender CLI")
    render.add_argument("--timeline", required=True)
    render.add_argument("--blender", default="blender")
    render.add_argument("--shots", nargs="+", help="render only these shot IDs")
    render.add_argument("--force", action="store_true", help="rerender existing clips")
    render.add_argument("--preview", action="store_true", help="render one frame at 25% resolution as a local smoke test")
    render.set_defaults(handler=command_render)
    assemble = subparsers.add_parser("assemble", help="assemble rendered clips with FFmpeg")
    assemble.add_argument("--timeline", required=True)
    assemble.add_argument("--ffmpeg", default="ffmpeg")
    assemble.set_defaults(handler=command_assemble)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.handler(args)
    except (TimelineValidationError, FileNotFoundError, ValueError, subprocess.CalledProcessError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
