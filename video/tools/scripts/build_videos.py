"""Master video rendering, ASS captioning, audio/video muxing, and frame inspection pipeline."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = VIDEO_ROOT / "source"
CONFIG_DIR = SOURCE_DIR / "configuration"
AUDIO_DIR = VIDEO_ROOT / "assets" / "audio"
RENDERS_DIR = VIDEO_ROOT / "renders"
EXPORTS_DIR = VIDEO_ROOT / "exports"

_IS_WIN = sys.platform == "win32"
_VENV_BIN = VIDEO_ROOT / ".venv" / ("Scripts" if _IS_WIN else "bin")
PYTHON_EXE = str(_VENV_BIN / ("python.exe" if _IS_WIN else "python"))
MANIM_EXE = str(_VENV_BIN / ("manim.exe" if _IS_WIN else "manim"))
FFMPEG = str(Path.home() / ".local" / "bin" / "ffmpeg.exe") if _IS_WIN else (shutil.which("ffmpeg") or str(Path.home() / ".local" / "bin" / "ffmpeg"))
FFPROBE = str(Path.home() / ".local" / "bin" / "ffprobe.exe") if _IS_WIN else (shutil.which("ffprobe") or str(Path.home() / ".local" / "bin" / "ffprobe"))

LONG_SCENES = [
    ("lf_01_04.py", "Scene01ColdOpen", "scene01"),
    ("lf_01_04.py", "Scene02SingleRank", "scene02"),
    ("lf_01_04.py", "Scene03RoleMatrix", "scene03"),
    ("lf_01_04.py", "Scene04Superposition", "scene04"),
    ("lf_05_08.py", "Scene05Uncertainty", "scene05"),
    ("lf_05_08.py", "Scene06PokeRule", "scene06"),
    ("lf_05_08.py", "Scene07DynamicsOptionality", "scene07"),
    ("lf_05_08.py", "Scene08Conclusion", "scene08"),
]


FFMPEG_THREADS = os.environ.get("RST_FFMPEG_THREADS", "2")


def _env_with_tools() -> dict[str, str]:
    env = os.environ.copy()
    extra = [
        str(Path.home() / ".local" / "bin"),
        r"C:\texlive\2025\bin\windows" if _IS_WIN else "/usr/local/texlive/2026/bin/x86_64-linux",
        str(_VENV_BIN),
    ]
    env["PATH"] = os.pathsep.join(extra) + os.pathsep + env.get("PATH", "")
    env["PYTHONPATH"] = str(VIDEO_ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    return env


def run_checked(cmd: list[str], cwd: Path | None = None) -> None:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=_env_with_tools(), check=True)


def format_ass_ts(sec: float) -> str:
    cs_total = int(round(sec * 100))
    h = cs_total // 360000
    m = (cs_total % 360000) // 6000
    s = (cs_total % 6000) // 100
    cs = cs_total % 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass_captions(
    beats: list[dict],
    out_ass: Path,
    play_res_x: int,
    play_res_y: int,
    font_size: int,
    margin_v: int,
    margin_lr: int,
    max_chars_per_line: int,
) -> None:
    """Create pixel-exact ASS captions positioned inside platform safe areas."""
    header = f"""[Script Info]
Title: RST Captions
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,IBM Plex Sans,{font_size},&H00EAF0F1,&H00EAF0F1,&H00120E0D,&H8C120E0D,0,0,0,0,100,100,0,0,3,12,0,2,{margin_lr},{margin_lr},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.rstrip()]
    for b in beats:
        txt = b["caption"].strip()
        wrapped = textwrap.wrap(txt, width=max_chars_per_line, break_long_words=False, break_on_hyphens=False)
        if len(wrapped) > 2:
            # Re-balance cleanly into 2 lines if slightly over
            mid = len(txt) // 2
            split_idx = txt.rfind(" ", 0, mid + 8)
            if split_idx == -1:
                split_idx = txt.find(" ", mid)
            if split_idx != -1:
                wrapped = [txt[:split_idx].strip(), txt[split_idx + 1:].strip()]
        txt_ass = r"\N".join(wrapped)
        lines.append(
            f"Dialogue: 0,{format_ass_ts(b['start'])},{format_ass_ts(b['end'])},Default,,0,0,0,,{txt_ass}"
        )
    out_ass.write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_manim_scene(
    scene_file: str,
    scene_class: str,
    cfg_file: Path,
    media_dir: Path,
    resolution: str,
    fps: int,
    skip_existing: bool = False,
) -> Path:
    if skip_existing and (media_dir / "videos").exists():
        existing = list((media_dir / "videos").rglob(f"{scene_class}.mp4"))
        if existing:
            print(f"[SKIP RENDER] Reusing {existing[0]}", flush=True)
            return existing[0]

    scene_path = SOURCE_DIR / "scenes" / scene_file
    w, h = resolution.split(",")
    cmd = [
        MANIM_EXE,
        "render",
        "-c", str(cfg_file),
        "--media_dir", str(media_dir),
        "--resolution", f"{w},{h}",
        "--fps", str(fps),
        "--format", "mp4",
        str(scene_path),
        scene_class,
    ]
    run_checked(cmd, cwd=VIDEO_ROOT)
    matches = list((media_dir / "videos").rglob(f"{scene_class}.mp4"))
    if not matches:
        raise FileNotFoundError(f"Expected rendered clip for {scene_class} in {media_dir}")
    return matches[0]


def assemble_long_form(
    preview: bool = False,
    only_scenes: set[str] | None = None,
    skip_existing: bool = False,
    assemble: bool = True,
) -> Path | None:
    manifest = json.loads((AUDIO_DIR / "timing_manifest.json").read_text(encoding="utf-8"))
    lf = manifest["long_form"]
    out_dir = RENDERS_DIR / ("previews" if preview else "long-form")
    out_dir.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    res = "854,480" if preview else "1920,1080"
    fps = 15 if preview else 30
    w_px, h_px = (854, 480) if preview else (1920, 1080)

    clip_paths: list[Path] = []
    for scene_file, scene_class, scene_id in LONG_SCENES:
        if only_scenes and scene_id not in only_scenes:
            continue
        media_dir = out_dir / f"manim_{scene_id}"
        clip = render_manim_scene(
            scene_file, scene_class, CONFIG_DIR / "manim_long.cfg", media_dir, res, fps, skip_existing=skip_existing
        )
        # Normalize each clip exactly to its target audio span duration
        target_dur = float(lf["scenes"][scene_id]["duration"])
        norm_clip = out_dir / f"{scene_id}_norm.mp4"
        run_checked([
            FFMPEG, "-y", "-threads", FFMPEG_THREADS, "-i", str(clip),
            "-vf", f"fps={fps},scale={w_px}:{h_px}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2",
            "-t", f"{target_dur:.4f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-an", str(norm_clip),
        ])
        clip_paths.append(norm_clip)

    if not assemble:
        return None

    all_norm = [out_dir / f"{scene_id}_norm.mp4" for _, _, scene_id in LONG_SCENES]
    missing = [str(p) for p in all_norm if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing normalized scene clips for assembly: {missing}")
    clip_paths = all_norm

    concat_txt = out_dir / "concat_list.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in clip_paths) + "\n",
        encoding="utf-8",
    )

    concat_silent = out_dir / "long_form_silent.mp4"
    run_checked([
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(concat_silent),
    ])

    ass_path = out_dir / "long_form_captions.ass"
    write_ass_captions(
        lf["beats"],
        ass_path,
        play_res_x=w_px,
        play_res_y=h_px,
        font_size=18 if preview else 38,
        margin_v=20 if preview else 44,
        margin_lr=40 if preview else 120,
        max_chars_per_line=68,
    )

    final_out = (out_dir / "rst-long-form-preview.mp4") if preview else (EXPORTS_DIR / "rst-long-form.mp4")
    ass_escaped = ass_path.as_posix().replace(":", r"\:")
    fonts_escaped = (VIDEO_ROOT / "assets" / "fonts").as_posix().replace(":", r"\:")
    run_checked([
        FFMPEG, "-y", "-threads", FFMPEG_THREADS,
        "-i", str(concat_silent),
        "-i", str(AUDIO_DIR / "long_form_master.wav"),
        "-i", str(EXPORTS_DIR / "rst-long-form.srt"),
        "-vf", f"ass='{ass_escaped}':fontsdir='{fonts_escaped}'",
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18" if not preview else "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
        "-movflags", "+faststart",
        str(final_out),
    ])
    return final_out


def assemble_short_form(preview: bool = False) -> Path:
    manifest = json.loads((AUDIO_DIR / "timing_manifest.json").read_text(encoding="utf-8"))
    sf = manifest["short_form"]
    out_dir = RENDERS_DIR / ("previews" if preview else "short-form")
    out_dir.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    res = "540,960" if preview else "1080,1920"
    fps = 15 if preview else 30
    w_px, h_px = (540, 960) if preview else (1080, 1920)
    target_dur = float(sf["total_duration"])

    media_dir = out_dir / "manim_short"
    clip = render_manim_scene(
        "short_form_scene.py", "ShortFormHookScene", CONFIG_DIR / "manim_short.cfg", media_dir, res, fps
    )
    norm_clip = out_dir / "short_form_silent.mp4"
    run_checked([
        FFMPEG, "-y", "-threads", FFMPEG_THREADS, "-i", str(clip),
        "-vf", f"fps={fps},scale={w_px}:{h_px}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2",
        "-t", f"{target_dur:.4f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-an", str(norm_clip),
    ])

    ass_path = out_dir / "short_form_captions.ass"
    write_ass_captions(
        sf["beats"],
        ass_path,
        play_res_x=w_px,
        play_res_y=h_px,
        font_size=22 if preview else 44,
        margin_v=195 if preview else 390,
        margin_lr=55 if preview else 120,
        max_chars_per_line=30,
    )

    final_out = (out_dir / "rst-short-form-preview.mp4") if preview else (EXPORTS_DIR / "rst-short-form.mp4")
    ass_escaped = ass_path.as_posix().replace(":", r"\:")
    fonts_escaped = (VIDEO_ROOT / "assets" / "fonts").as_posix().replace(":", r"\:")
    run_checked([
        FFMPEG, "-y", "-threads", FFMPEG_THREADS,
        "-i", str(norm_clip),
        "-i", str(AUDIO_DIR / "short_form_master.wav"),
        "-i", str(EXPORTS_DIR / "rst-short-form.srt"),
        "-vf", f"ass='{ass_escaped}':fontsdir='{fonts_escaped}'",
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18" if not preview else "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
        "-movflags", "+faststart",
        str(final_out),
    ])
    return final_out


def main() -> None:
    parser = argparse.ArgumentParser(description="Render and assemble RST explainer videos.")
    parser.add_argument("--long", action="store_true", help="Build long-form 16:9 video.")
    parser.add_argument("--short", action="store_true", help="Build short-form 9:16 video.")
    parser.add_argument("--all", action="store_true", help="Build both videos.")
    parser.add_argument("--preview", action="store_true", help="Render low-resolution preview.")
    parser.add_argument("--scenes", nargs="*", help="Subset of long-form scene IDs (e.g., scene01 scene02).")
    parser.add_argument("--skip-existing", action="store_true", help="Reuse existing rendered scene MP4s.")
    parser.add_argument("--no-assemble", action="store_true", help="Render selected scenes without final mux.")
    args = parser.parse_args()

    do_long = args.all or args.long
    do_short = args.all or args.short
    if not (do_long or do_short):
        do_long = do_short = True

    if do_long:
        out = assemble_long_form(
            preview=args.preview,
            only_scenes=set(args.scenes) if args.scenes else None,
            skip_existing=args.skip_existing,
            assemble=not args.no_assemble,
        )
        if out:
            print(f"Built long-form video: {out}")
    if do_short:
        out = assemble_short_form(preview=args.preview)
        print(f"Built short-form video: {out}")


if __name__ == "__main__":
    main()
