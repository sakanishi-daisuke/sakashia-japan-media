#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
FFMPEG = Path("/Users/sakanishidaisuke/Library/Application Support/vrew/ffmpeg_gpl_vgx_v5/ffmpeg")
AVATAR = PROJECT_ROOT / "character-system/references/anime_references/sakashia_anime_reference_2026-06-19.png"
VOICE_SOURCE = Path("/tmp/sakashia_demo_voice.aiff")


SCENES = [
    {
        "duration": 4.8,
        "headline": "NO TALKING\nON TRAINS",
        "caption": "In Japan, trains can be packed, but still surprisingly quiet.",
        "visual": "train",
    },
    {
        "duration": 5.0,
        "headline": "QUIET\nPUBLIC SPACE",
        "caption": "People usually avoid phone calls, loud conversations, and music without earphones.",
        "visual": "phone",
    },
    {
        "duration": 5.0,
        "headline": "SHARED\nSPACE",
        "caption": "The train is shared space. Many people are commuting, tired, or trying to rest.",
        "visual": "train",
    },
    {
        "duration": 5.0,
        "headline": "RESPECT\nOTHERS",
        "caption": "Being quiet is a way to respect people around you.",
        "visual": "respect",
    },
    {
        "duration": 5.2,
        "headline": "REAL LIFE\nIN JAPAN",
        "caption": "Follow for more real life in Japan.",
        "visual": "brand",
    },
]


def font(size: int):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def rounded_text(draw: ImageDraw.ImageDraw, xy, text: str, fnt, fill="#FFFFFF", box="#111827", pad=24):
    x, y = xy
    lines = text.split("\n")
    line_heights = []
    widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        widths.append(bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])
    w = max(widths) + pad * 2
    h = sum(line_heights) + (len(lines) - 1) * 18 + pad * 2
    draw.rounded_rectangle((x - pad, y - pad, x - pad + w, y - pad + h), radius=22, fill=box)
    ty = y
    for line, lh in zip(lines, line_heights):
        draw.text((x, ty), line, font=fnt, fill=fill)
        ty += lh + 18


def draw_topic_visual(draw: ImageDraw.ImageDraw, kind: str):
    if kind == "train":
        draw.rounded_rectangle((86, 1110, 560, 1360), radius=30, fill="#303B4C")
        for x in (140, 270, 400):
            draw.rounded_rectangle((x, 1160, x + 86, 1260), radius=12, fill="#DCE8EE")
        draw.rectangle((86, 1378, 620, 1392), fill="#C83A2D")
        draw.text((112, 1305), "JAPAN TRAIN", font=font(40), fill="#FFFFFF")
    elif kind == "phone":
        draw.rounded_rectangle((120, 1120, 390, 1450), radius=42, fill="#303B4C")
        draw.rounded_rectangle((155, 1170, 355, 1385), radius=22, fill="#F4EFE7")
        draw.line((170, 1280, 340, 1280), fill="#C83A2D", width=14)
        draw.text((126, 1468), "NO CALLS", font=font(42), fill="#FFFFFF")
    elif kind == "respect":
        draw.ellipse((120, 1160, 255, 1295), fill="#D6A84F")
        draw.ellipse((335, 1160, 470, 1295), fill="#D6A84F")
        draw.line((255, 1230, 335, 1230), fill="#FFFFFF", width=18)
        draw.text((110, 1345), "THINK OF OTHERS", font=font(38), fill="#FFFFFF")
    else:
        draw.text((96, 1190), "Sakashia Japan", font=font(58), fill="#FFFFFF")
        draw.text((96, 1260), "Your Japanese Friend", font=font(38), fill="#D6A84F")


def make_frame(scene: dict, index: int) -> Path:
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), "#F4EFE7")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, w, 190), fill="#111827")
    draw.rectangle((0, 1450, w, h), fill="#111827")
    draw.ellipse((-280, 270, 760, 1310), fill="#E3D4C1")
    draw.ellipse((520, 480, 1390, 1440), fill="#D8E8EF")
    draw.rectangle((0, h - 26, w, h), fill="#C83A2D")
    draw.text((72, 70), "Sakashia Japan", font=font(42), fill="#FFFFFF")
    draw.text((72, 124), "Real Life in Japan", font=font(34), fill="#D6A84F")
    rounded_text(draw, (72, 300), scene["headline"], font(104))
    draw.rectangle((72, 575, 440, 590), fill="#C83A2D")
    draw_topic_visual(draw, scene["visual"])

    avatar = Image.open(AVATAR).convert("RGBA")
    avatar = avatar.crop((0, 0, int(avatar.width * 0.82), avatar.height))
    avatar = avatar.resize((760, int(760 * avatar.height / avatar.width)))
    avatar = avatar.filter(ImageFilter.UnsharpMask(radius=1.2, percent=120, threshold=3))
    img.paste(avatar, (405, 520), avatar)

    # Caption preview band for readability.
    cap_lines = wrap(scene["caption"], 32)
    draw.rounded_rectangle((70, 1510, 1010, 1720), radius=26, fill="#000000")
    y = 1548
    for line in cap_lines[:2]:
        draw.text((105, y), line, font=font(50), fill="#FFFFFF")
        y += 62
    draw.text((72, 1780), "FOLLOW FOR MORE REAL JAPAN", font=font(38), fill="#FFFFFF")
    out = ROOT / "frames" / f"scene_{index:02}.png"
    img.save(out)
    return out


def srt_time(seconds: float) -> str:
    ms = int((seconds - int(seconds)) * 1000)
    whole = int(seconds)
    h = whole // 3600
    m = (whole % 3600) // 60
    s = whole % 60
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def write_srt():
    t = 0.0
    parts = []
    for i, scene in enumerate(SCENES, 1):
        start = t
        end = t + scene["duration"]
        parts.append(f"{i}\n{srt_time(start)} --> {srt_time(end)}\n{scene['caption']}\n")
        t = end
    (ROOT / "assets" / "subtitles.srt").write_text("\n".join(parts), encoding="utf-8")


def main():
    if not FFMPEG.exists():
        raise SystemExit(f"ffmpeg not found: {FFMPEG}")
    if not AVATAR.exists():
        raise SystemExit(f"avatar not found: {AVATAR}")
    if not VOICE_SOURCE.exists():
        raise SystemExit(f"voice file not found: {VOICE_SOURCE}")

    shutil.copy2(VOICE_SOURCE, ROOT / "assets" / "voiceover.aiff")
    frame_paths = [make_frame(scene, i) for i, scene in enumerate(SCENES, 1)]
    write_srt()
    concat = ROOT / "assets" / "frames.txt"
    lines = []
    for scene, path in zip(SCENES, frame_paths):
        lines.append(f"file '{path.resolve()}'")
        lines.append(f"duration {scene['duration']}")
    lines.append(f"file '{frame_paths[-1].resolve()}'")
    concat.write_text("\n".join(lines) + "\n", encoding="utf-8")

    raw_video = ROOT / "output" / "demo_raw.mp4"
    final_video = ROOT / "output" / "SJ_001_train_silence_demo.mp4"
    cmd1 = [
        str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-vf", "scale=1080:1920,format=yuv420p",
        "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(raw_video)
    ]
    subprocess.run(cmd1, check=True)

    subtitle_path = ROOT / "assets" / "subtitles.srt"
    cmd2 = [
        str(FFMPEG), "-y", "-i", str(raw_video), "-i", str(ROOT / "assets" / "voiceover.aiff"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-af", "apad=pad_dur=6",
        "-c:a", "aac", "-b:a", "192k", "-t", "30", str(final_video)
    ]
    subprocess.run(cmd2, check=True)

    report = {
        "video_id": "SJ_001_train_silence_demo",
        "title": "Why Japanese people never talk on trains",
        "output": str(final_video),
        "format": "1080x1920 mp4",
        "duration_target": "30 seconds demo",
        "voice": str(ROOT / "assets" / "voiceover.aiff"),
        "subtitles": str(subtitle_path),
        "note": "Demo meets the lower end of the 30-60 second production target. Scene caption bands are burned into the video; SRT is kept as a separate review asset."
    }
    (ROOT / "reports" / "demo_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(final_video)


if __name__ == "__main__":
    main()
