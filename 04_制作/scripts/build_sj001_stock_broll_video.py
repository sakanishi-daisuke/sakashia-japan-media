#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
FFMPEG = Path("/Users/sakanishidaisuke/Library/Application Support/vrew/ffmpeg_gpl_vgx_v5/ffmpeg")
FONT = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
RAW = ROOT / "04_制作/free_stock_broll/SJ_001/raw"
WORK = ROOT / "04_制作/free_stock_broll/SJ_001/selected"
OUT = ROOT / "04_制作/renders/SJ_001"
REPORT = ROOT / "04_制作/free_stock_broll/SJ_001"


SCENES = [
    {
        "id": "01",
        "src": RAW / "pexels_17371342_arrival_on_subway_japan.mp4",
        "start": 2.0,
        "duration": 4.5,
        "caption": "Packed, but quiet?",
        "sub": "In Japan, trains can be packed, but still surprisingly quiet.",
        "crop_x": "(iw-1080)/2+120",
    },
    {
        "id": "02",
        "src": RAW / "pixabay_66410_train_platform_station.mp4",
        "start": 4.0,
        "duration": 4.5,
        "caption": "No loud calls",
        "sub": "People usually avoid phone calls and loud conversations.",
        "crop_x": "(iw-1080)/2-170",
    },
    {
        "id": "03",
        "src": RAW / "pixabay_48588_japan_crossing_train.mp4",
        "start": 1.0,
        "duration": 4.0,
        "caption": "Why?",
        "sub": "Because trains are shared space.",
        "crop_x": "(iw-1080)/2+260",
    },
    {
        "id": "04",
        "src": RAW / "pixabay_66410_train_platform_station.mp4",
        "start": 9.0,
        "duration": 5.0,
        "caption": "Shared space",
        "sub": "Many people are commuting, tired, or trying to rest.",
        "crop_x": "(iw-1080)/2+220",
    },
    {
        "id": "05",
        "src": RAW / "pexels_17371342_arrival_on_subway_japan.mp4",
        "start": 9.0,
        "duration": 5.0,
        "caption": "Respect others",
        "sub": "Being quiet is a simple way to respect people around you.",
        "crop_x": "(iw-1080)/2+260",
    },
    {
        "id": "06",
        "src": RAW / "pixabay_48588_japan_crossing_train.mp4",
        "start": 6.0,
        "duration": 4.5,
        "caption": "Not everyone",
        "sub": "It is not that Japanese people never talk.",
        "crop_x": "(iw-1080)/2+120",
    },
    {
        "id": "07",
        "src": RAW / "pixabay_66410_train_platform_station.mp4",
        "start": 15.0,
        "duration": 4.5,
        "caption": "Different manners",
        "sub": "Public space has different manners.",
        "crop_x": "(iw-1080)/2+180",
    },
    {
        "id": "08",
        "src": RAW / "pixabay_205346_fuji_shinkansen_bridge.mp4",
        "start": 0.5,
        "duration": 4.0,
        "caption": "Real Life in Japan",
        "sub": "Follow for more real life in Japan.",
        "crop_x": "(iw-1080)/2-140",
    },
]

NARRATION = """In Japan, trains can be packed, but still surprisingly quiet.
People usually avoid phone calls, loud conversations, and music without earphones.
Why?
Because trains are shared space.
Many people are commuting, tired, or trying to rest.
So being quiet is a simple way to respect people around you.
It is not that Japanese people never talk.
It is that public space has different manners.
Follow for more real life in Japan.
"""


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if FONT.exists():
        return ImageFont.truetype(str(FONT), size)
    return ImageFont.load_default()


def make_overlay(scene: dict) -> Path:
    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((0, 0, 1080, 190), fill=(0, 0, 0, 132))
    draw.rectangle((0, 1500, 1080, 1920), fill=(0, 0, 0, 168))

    headline_font = load_font(74)
    subtitle_font = load_font(47)
    brand_font = load_font(42)
    tagline_font = load_font(34)

    draw.text((70, 62), scene["caption"], font=headline_font, fill=(255, 255, 255, 255))
    y = 1542
    for line in wrap(scene["sub"], 31)[:3]:
        draw.text((70, y), line, font=subtitle_font, fill=(255, 255, 255, 255))
        y += 60
    draw.text((70, 1740), "Sakashia Japan", font=brand_font, fill=(255, 255, 255, 255))
    draw.text((70, 1792), "Real Life in Japan", font=tagline_font, fill=(214, 168, 79, 255))

    out = WORK / f"overlay_{scene['id']}.png"
    overlay.save(out)
    return out


def build_scene(scene: dict) -> Path:
    output = WORK / f"scene_{scene['id']}.mp4"
    if not scene["src"].exists():
        raise SystemExit(f"missing source: {scene['src']}")
    overlay = make_overlay(scene)
    video_filter = (
        f"[0:v]scale=-2:1920,crop=1080:1920:{scene['crop_x']}:0,format=rgba[base];"
        "[base][1:v]overlay=0:0,format=yuv420p[v]"
    )
    run([
        str(FFMPEG),
        "-y",
        "-ss",
        str(scene["start"]),
        "-t",
        str(scene["duration"]),
        "-i",
        str(scene["src"]),
        "-i",
        str(overlay),
        "-an",
        "-filter_complex",
        video_filter,
        "-map",
        "[v]",
        "-r",
        "30",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(output),
    ])
    return output


def generate_voice() -> Path:
    text_file = WORK / "SJ_001_narration.txt"
    voice = WORK / "SJ_001_voiceover.aiff"
    text_file.write_text(NARRATION, encoding="utf-8")
    if voice.exists() and voice.stat().st_size > 4096:
        return voice
    run(["say", "-v", "Daniel", "-r", "165", "-o", str(voice), "-f", str(text_file)])
    return voice


def concat_scenes(scene_files: list[Path]) -> Path:
    list_file = WORK / "concat_scenes.txt"
    list_file.write_text(
        "".join(f"file '{p.resolve()}'\n" for p in scene_files),
        encoding="utf-8",
    )
    raw = WORK / "SJ_001_stock_broll_silent.mp4"
    run([
        str(FFMPEG),
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(list_file),
        "-c",
        "copy",
        str(raw),
    ])
    return raw


def mux_audio(video: Path, voice: Path) -> Path:
    final = OUT / "SJ_001_train_silence_stock_broll.mp4"
    voice_m4a = WORK / "SJ_001_voiceover.m4a"
    total_duration = sum(scene["duration"] for scene in SCENES)
    run([
        str(FFMPEG),
        "-y",
        "-i",
        str(voice),
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        str(voice_m4a),
    ])
    run([
        str(FFMPEG),
        "-y",
        "-i",
        str(video),
        "-i",
        str(voice_m4a),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "copy",
        "-t",
        f"{total_duration:.2f}",
        str(final),
    ])
    return final


def write_report(final: Path, voice: Path) -> None:
    asset_manifest = {
        "video_id": "SJ_001",
        "title": "Why Japanese people never talk on trains",
        "output": str(final),
        "voiceover": str(voice),
        "license_review": {
            "pexels": "Pexels license allows free use, modification, and social media posting; attribution is not required.",
            "pixabay": "Pixabay Content License allows free use, modification, and no required attribution, subject to prohibited uses.",
        },
        "sources": [
            {
                "provider": "Pexels",
                "title": "Arrival on the subway, Japan",
                "creator": "Hyeogjin HONG",
                "source_url": "https://www.pexels.com/video/arrival-on-the-subway-japan-17371342/",
                "local_file": str(RAW / "pexels_17371342_arrival_on_subway_japan.mp4"),
                "usage": "subway arrival and platform context",
            },
            {
                "provider": "Pixabay",
                "title": "Train, Platform, Train Station",
                "creator": "魔理沙のズボラ飯",
                "source_url": "https://pixabay.com/videos/search/japan%20train/",
                "local_file": str(RAW / "pixabay_66410_train_platform_station.mp4"),
                "usage": "station platform and shared-space context",
            },
            {
                "provider": "Pixabay",
                "title": "Japan train crossing",
                "creator": "Pixabay contributor",
                "source_url": "https://pixabay.com/videos/search/japan%20train/",
                "local_file": str(RAW / "pixabay_48588_japan_crossing_train.mp4"),
                "usage": "daily railway environment",
            },
            {
                "provider": "Pixabay",
                "title": "Mount Fuji, River, Railway Bridge",
                "creator": "Kanenori",
                "source_url": "https://pixabay.com/videos/search/japan%20train/",
                "local_file": str(RAW / "pixabay_205346_fuji_shinkansen_bridge.mp4"),
                "usage": "closing visual only",
            },
        ],
        "checks": [
            "Rendered 1080x1920 vertical MP4.",
            "Used no source audio from stock clips.",
            "Avoided close-up identifiable faces where possible through vertical crop.",
            "Still requires human approval before public posting.",
        ],
    }
    (REPORT / "SJ_001_stock_broll_asset_manifest.json").write_text(
        json.dumps(asset_manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def main() -> None:
    if not FFMPEG.exists():
        raise SystemExit(f"ffmpeg not found: {FFMPEG}")
    if not FONT.exists():
        raise SystemExit(f"font not found: {FONT}")
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in WORK.glob("scene_*.mp4"):
        old.unlink()

    scene_files = [build_scene(scene) for scene in SCENES]
    voice = generate_voice()
    silent = concat_scenes(scene_files)
    final = mux_audio(silent, voice)
    write_report(final, voice)
    print(final)


if __name__ == "__main__":
    main()
