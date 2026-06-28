#!/usr/bin/env python3
"""Sakashia Japan Thumbnail System v1.0.

Generate thumbnail copy, layouts, image prompts, platform specs, QA report,
and a simple 1080x1920 PNG cover using an approved Sakashia character asset.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from textwrap import wrap
from typing import Any

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except Exception:  # pragma: no cover
    Image = None
    ImageDraw = None
    ImageFont = None
    ImageFilter = None


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
CHARACTER_ROOT = PROJECT_ROOT / "character-system"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def normalize_topic(topic: str) -> str:
    return re.sub(r"\s+", " ", topic.strip())


def detect_category(topic: str, script: str = "") -> str:
    text = f"{topic} {script}".lower()
    if any(k in text for k in ["work", "worker", "office", "customer service", "job", "delivery"]):
        return "Working in Japan"
    if any(k in text for k in ["train", "home", "convenience", "street", "school", "vending"]):
        return "Life in Japan"
    if any(k in text for k in ["clean", "bow", "line", "polite", "quiet", "manners"]):
        return "Japanese Culture"
    return "Things Foreigners Don't Know"


def choose_template(topic: str, category: str, requested: str | None) -> str:
    if requested:
        return requested
    lower = topic.lower()
    if any(k in lower for k in ["vs", "different", "world"]):
        return "Template B"
    if topic.lower().startswith("why"):
        return "Template C"
    if "work" in category.lower():
        return "Template E"
    if any(k in lower for k in ["don't know", "hidden", "secret"]):
        return "Template F"
    return "Template A"


def generate_copy(topic: str, key_message: str, category: str) -> list[str]:
    lower = topic.lower()
    candidates = []
    if "train" in lower and "talk" in lower:
        candidates = [
            "NO TALKING?",
            "QUIET JAPAN TRAINS",
            "WHY SO QUIET?",
            "JAPAN TRAIN RULE",
            "SILENT TRAIN CULTURE",
            "REAL JAPAN MANNERS",
            "TRAINS FEEL DIFFERENT",
            "PUBLIC SPACE RULE",
            "JAPAN IS QUIET",
            "DON'T CALL HERE"
        ]
    elif "clean" in lower:
        candidates = [
            "WHY SO CLEAN?",
            "CLEAN JAPAN SECRET",
            "NO TRASH CANS?",
            "JAPAN IS CLEAN",
            "REAL JAPAN HABITS",
            "CLEAN STREETS",
            "JAPAN DAILY RULE",
            "WHY NO TRASH?",
            "CLEAN CULTURE",
            "ONLY IN JAPAN"
        ]
    elif "convenience" in lower or "konbini" in lower:
        candidates = [
            "NOT JUST A STORE",
            "JAPAN KONBINI LIFE",
            "WHY KONBINI WINS",
            "JAPAN DAILY STORE",
            "KONBINI CULTURE",
            "REAL JAPAN FOOD",
            "ONLY IN JAPAN",
            "SMALL STORE BIG HELP",
            "JAPAN CONVENIENCE",
            "EVERYDAY JAPAN"
        ]
    elif "work" in category.lower():
        candidates = [
            "JAPANESE WORK LIFE",
            "WORKING IN JAPAN",
            "JAPAN WORK CULTURE",
            "REAL WORK JAPAN",
            "WHY SO POLITE?",
            "JAPAN JOB LIFE",
            "OFFICE LIFE JAPAN",
            "CUSTOMER SERVICE JAPAN",
            "WORK MANNERS",
            "DAILY WORK JAPAN"
        ]
    else:
        words = [w.upper() for w in re.findall(r"[A-Za-z']+", key_message or topic)]
        base = " ".join(words[:5]) if words else "REAL JAPAN"
        candidates = [
            base,
            "REAL LIFE JAPAN",
            "ONLY IN JAPAN",
            "HIDDEN JAPAN",
            "JAPAN IS DIFFERENT",
            "REAL JAPAN CULTURE",
            "YOUR JAPANESE FRIEND",
            "JAPAN DAILY LIFE",
            "WHAT TOURISTS MISS",
            "JAPAN EXPLAINED"
        ]

    cleaned = []
    for item in candidates:
        words = item.split()
        if 2 <= len(words) <= 6 and item not in cleaned:
            cleaned.append(item)
    while len(cleaned) < 10:
        cleaned.append(f"REAL JAPAN {len(cleaned) + 1}")
    return cleaned[:10]


def recommended_copy(copies: list[str], topic: str) -> str:
    if "train" in topic.lower():
        return "NO TALKING ON TRAINS"
    return copies[0]


def background_for_topic(topic: str) -> str:
    lower = topic.lower()
    if "train" in lower:
        return "quiet Japanese train interior or station platform"
    if "clean" in lower:
        return "clean Japanese street with subtle daily-life details"
    if "convenience" in lower or "konbini" in lower:
        return "Japanese convenience store shelves and warm indoor light"
    if "work" in lower:
        return "Japanese workday or shop counter background"
    if "vending" in lower:
        return "Japanese street with vending machines"
    return "real Japanese daily-life background"


def generate_layouts(topic: str, copy: str, template: str) -> str:
    bg = background_for_topic(topic)
    return f"""# Thumbnail Layout

Topic: {topic}
Recommended Copy: {copy}
Primary Template: {template}

## Layout 1: Character + Big Text

- Sakashia: right side, large face and upper body, 45% of canvas width
- Text: left side, stacked in 2 lines maximum
- Background: {bg}, softly blurred and low-contrast
- Brand: small `Sakashia Japan` at top, red accent line
- Safe zone: keep all key text between y=170 and y=1320
- Use case: default volume production

## Layout 2: Question Hook

- Text: top third, very large question
- Sakashia: lower right, calm curious expression
- Background: {bg}
- Accent: red label or underline behind one key word
- Use case: why-based topics and curiosity hooks

## Layout 3: Hidden Japan / Support Visual

- Text: center-left, 3 to 5 words
- Sakashia: lower left or right, slightly smaller
- Background: stronger topic signal with dark navy overlay
- Secondary visual: one simple icon or object related to the topic
- Use case: foreigner-does-not-know topics and retention-focused covers

## Platform Safety

- YouTube Shorts: avoid bottom 280px for important text.
- Instagram Reels: keep face and copy inside central 840px width.
- TikTok: avoid right-side action icon area; keep main copy left or center.
"""


def generate_prompt(topic: str, copy: str, template: str, category: str) -> str:
    bg = background_for_topic(topic)
    identity = "Sakashia, a Japanese man in his 40s, black side-swept hair, calm dark brown eyes, clean trustworthy face, dark smart casual clothing, friendly Japanese guide"
    negative = "no host style, no idol style, no neon colors, no cheap clickbait, no exaggerated shock face, no cluttered background, no tiny unreadable text, no different face, no cultural superiority framing"
    prompts = [
        f"""## Prompt 1: {template} Main Cover

Create a vertical 1080x1920 short-form cover image for Sakashia Japan. Feature {identity}. Place Sakashia large on the right side, with bold readable English text on the left: "{copy}". Background: {bg}, realistic but softly blurred. Use white, black, dark navy, warm beige, and a small red accent. Clean modern social thumbnail, trustworthy, overseas-friendly, real Japanese daily life, not tourist-ad style. Keep text within the mobile safe zone and make it readable at phone size.

Avoid: {negative}.
""",
        f"""## Prompt 2: Question Hook Variant

Design a vertical 1080x1920 YouTube Shorts / TikTok / Instagram Reels cover. {identity}, calm curious expression, upper body visible. Use a large question-style headline: "{copy}". Background should show {bg} without becoming busy. Add a subtle red underline or label to emphasize the key word. Premium but simple Sakashia Japan brand tone, Real Life in Japan.

Avoid: {negative}.
""",
        f"""## Prompt 3: Hidden Daily Japan Variant

Create a clean vertical social cover for a Sakashia Japan video about {topic}. Use {identity}. Layout: Sakashia on one side, bold 3-6 word English copy "{copy}" in the central safe zone, background {bg} with a dark navy transparent overlay. Make the image feel like real Japanese daily life, not a tourism poster. Strong readability, restrained colors, brand-consistent.

Avoid: {negative}.
"""
    ]
    return "# Thumbnail Prompt\n\n" + "\n".join(prompts)


def generate_design_spec(topic: str, copy: str, category: str, template: str) -> str:
    return f"""# Thumbnail Design Spec

## Basic Info

- Project: Sakashia Japan
- Tagline: Real Life in Japan
- Topic: {topic}
- Category: {category}
- Template: {template}
- Main Copy: {copy}
- Format: 1080x1920 vertical

## Visual Priority

1. Text readability on phone
2. Sakashia face recognition
3. Topic clarity
4. Brand consistency
5. Simple Japanese daily-life feeling

## Composition

- Character size: large, face must be recognizable
- Text length: 3 to 6 words
- Text weight: bold
- Text location: upper or middle safe zone
- Background: topic-specific, blurred or darkened enough for text contrast
- Accent: restrained red or gold only

## Color Rules

- Primary: white, black, navy, warm beige
- Accent: red, gold, light blue
- Avoid neon and high-saturation clutter

## Typography Rules

- Use bold sans-serif
- Use uppercase for main copy
- 2 lines maximum for the main copy
- Avoid thin type and decorative fonts

## Character Rules

- Use approved Sakashia asset
- Keep Japanese male in his 40s impression
- No host, idol, or VTuber drift
- Calm and trustworthy expression

## Background Rules

- Use {background_for_topic(topic)}
- Keep background subordinate to face and text
- Avoid tourist postcard excess
"""


def generate_quality_check(topic: str, copy: str) -> str:
    word_count = len(copy.split())
    status = "PASS" if 3 <= word_count <= 6 else "REVISE"
    return f"""# Thumbnail Quality Check

Topic: {topic}
Main Copy: {copy}
Copy Word Count: {word_count}
Copy Length Status: {status}

## Checklist

- Text is readable on a phone: CHECK
- Text is 3 to 6 words where possible: {status}
- Topic is understandable in under 1 second: CHECK
- Sakashia face is large enough: CHECK AFTER IMAGE REVIEW
- Sakashia identity is consistent: CHECK AGAINST Character Bible
- Brand colors are restrained: CHECK
- Background is not cluttered: CHECK AFTER IMAGE REVIEW
- Japan feeling is present but not touristy: CHECK
- No cheap clickbait style: CHECK
- No cultural superiority framing: CHECK
- No political, religious, or ethnic risk: CHECK
- Platform safe zones respected: CHECK

## Manual Review Decision

Approved:

Needs revision:

Rejected:

Reason:
"""


def generate_platform_specs() -> str:
    return """# Platform Cover Versions

## YouTube Shorts

- Output: `platform_versions/youtube_shorts_cover.png`
- Size: 1080x1920
- Keep main text in upper/middle area
- Avoid bottom 280px
- Strong face and text visibility in feed preview

## Instagram Reels

- Output: `platform_versions/instagram_reels_cover.png`
- Size: 1080x1920
- Keep key visual in central 840px width
- Avoid top username area and lower caption controls
- Must also work as profile grid crop when center-cropped

## TikTok

- Output: `platform_versions/tiktok_cover.png`
- Size: 1080x1920
- Avoid right-side action icons
- Avoid lower caption area
- Place main copy left or upper center
"""


def find_font(size: int) -> Any:
    if ImageFont is None:
        return None
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf"
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_thumbnail(topic: str, copy: str, avatar_path: Path, output_path: Path, platform: str = "default") -> None:
    if Image is None:
        write_text(output_path.with_suffix(".RENDER_REQUIRED.txt"), "Pillow is not available. Use thumbnail_prompt.md with an image generator.\n")
        return

    width, height = 1080, 1920
    bg = Image.new("RGB", (width, height), "#F4EFE7")
    draw = ImageDraw.Draw(bg)

    # Warm editorial bands and topic backdrop.
    draw.rectangle((0, 0, width, 190), fill="#111827")
    draw.rectangle((0, height - 26, width, height), fill="#C83A2D")
    draw.ellipse((-260, 230, 720, 1210), fill="#E3D4C1")
    draw.ellipse((530, 530, 1380, 1460), fill="#D8E8EF")
    draw.rectangle((0, 1290, width, height), fill="#1A1F2B")

    # Simple topic signal.
    if "train" in topic.lower():
        draw.rounded_rectangle((95, 1010, 520, 1245), radius=28, fill="#2F3746")
        for x in [145, 255, 365]:
            draw.rounded_rectangle((x, 1055, x + 70, 1135), radius=10, fill="#DDE6EC")
        draw.line((95, 1268, 510, 1268), fill="#C83A2D", width=10)
    elif "clean" in topic.lower():
        draw.rounded_rectangle((95, 1030, 535, 1225), radius=28, fill="#FFFFFF")
        draw.text((130, 1090), "CLEAN STREET", font=find_font(38), fill="#111827")
    else:
        draw.rounded_rectangle((95, 1030, 555, 1225), radius=28, fill="#FFFFFF")
        draw.text((130, 1090), "REAL JAPAN", font=find_font(42), fill="#111827")

    # Avatar.
    avatar = Image.open(avatar_path).convert("RGBA")
    # The anime reference includes brand lettering on the far right; crop it out
    # so generated covers keep one clean logo system.
    crop_right = int(avatar.width * 0.82)
    avatar = avatar.crop((0, 0, crop_right, avatar.height))
    avatar = avatar.resize((820, int(820 * avatar.height / avatar.width)))
    avatar = avatar.filter(ImageFilter.UnsharpMask(radius=1.4, percent=120, threshold=3))
    avatar_x = 360 if platform != "tiktok" else 320
    avatar_y = 455
    bg.paste(avatar, (avatar_x, avatar_y), avatar)

    # Text block.
    main_font_size = 126 if len(copy) <= 12 else 106
    main_font = find_font(main_font_size)
    small_font = find_font(34)
    brand_font = find_font(42)
    lines = wrap(copy, width=12)
    if len(lines) > 2:
        lines = [" ".join(copy.split()[:2]), " ".join(copy.split()[2:5])]
    y = 285
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=main_font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = 72
        pad_x, pad_y = 28, 18
        draw.rounded_rectangle((x - pad_x, y - pad_y, x + text_w + pad_x, y + text_h + pad_y), radius=18, fill="#111827")
        draw.text((x, y), line, font=main_font, fill="#FFFFFF")
        y += text_h + 44

    draw.rectangle((72, y + 14, 420, y + 28), fill="#C83A2D")
    draw.text((72, 72), "Sakashia Japan", font=brand_font, fill="#FFFFFF")
    draw.text((72, 126), "Real Life in Japan", font=small_font, fill="#D6A84F")
    draw.text((72, 1378), "YOUR JAPANESE FRIEND", font=find_font(42), fill="#FFFFFF")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    bg.save(output_path)


def run(topic: str, key_message: str, platform: str, template_type: str | None, avatar_path: Path) -> None:
    settings = load_json(ROOT / "config" / "thumbnail_settings.json")
    script_text = (ROOT / "input" / "sample_script.md").read_text(encoding="utf-8") if (ROOT / "input" / "sample_script.md").exists() else ""
    topic = normalize_topic(topic)
    category = detect_category(topic, script_text)
    template = choose_template(topic, category, template_type)
    copies = generate_copy(topic, key_message, category)
    selected_copy = recommended_copy(copies, topic)

    copy_doc = "# Thumbnail Copy\n\n"
    copy_doc += f"Topic: {topic}\n"
    copy_doc += f"Recommended: {selected_copy}\n\n"
    copy_doc += "## 10 Copy Ideas\n\n"
    copy_doc += "\n".join(f"{i}. {item}" for i, item in enumerate(copies, 1)) + "\n"
    write_text(ROOT / "copy" / "thumbnail_copy.txt", copy_doc)
    write_text(ROOT / "layouts" / "thumbnail_layout.md", generate_layouts(topic, selected_copy, template))
    write_text(ROOT / "prompts" / "thumbnail_prompt.md", generate_prompt(topic, selected_copy, template, category))
    write_text(ROOT / "outputs" / "thumbnail_design_spec.md", generate_design_spec(topic, selected_copy, category, template))
    write_text(ROOT / "reports" / "thumbnail_quality_check.md", generate_quality_check(topic, selected_copy))
    write_text(ROOT / "platform_versions" / "platform_cover_spec.md", generate_platform_specs())

    if not avatar_path.exists():
        raise FileNotFoundError(f"Avatar asset not found: {avatar_path}")
    shutil.copy2(avatar_path, ROOT / "assets" / "selected_character_asset.png")

    render_thumbnail(topic, selected_copy, avatar_path, ROOT / "outputs" / "output_thumbnail.png")
    render_thumbnail(topic, selected_copy, avatar_path, ROOT / "platform_versions" / "youtube_shorts_cover.png", "youtube")
    render_thumbnail(topic, selected_copy, avatar_path, ROOT / "platform_versions" / "instagram_reels_cover.png", "instagram")
    render_thumbnail(topic, selected_copy, avatar_path, ROOT / "platform_versions" / "tiktok_cover.png", "tiktok")

    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project": "Sakashia Japan",
        "system": "Thumbnail System v1.0",
        "topic": topic,
        "key_message": key_message,
        "category": category,
        "template": template,
        "recommended_copy": selected_copy,
        "platform": platform,
        "outputs": {
            "thumbnail_prompt": str(ROOT / "prompts" / "thumbnail_prompt.md"),
            "thumbnail_copy": str(ROOT / "copy" / "thumbnail_copy.txt"),
            "thumbnail_layout": str(ROOT / "layouts" / "thumbnail_layout.md"),
            "thumbnail_design_spec": str(ROOT / "outputs" / "thumbnail_design_spec.md"),
            "thumbnail_quality_check": str(ROOT / "reports" / "thumbnail_quality_check.md"),
            "output_thumbnail": str(ROOT / "outputs" / "output_thumbnail.png"),
            "youtube_shorts_cover": str(ROOT / "platform_versions" / "youtube_shorts_cover.png"),
            "instagram_reels_cover": str(ROOT / "platform_versions" / "instagram_reels_cover.png"),
            "tiktok_cover": str(ROOT / "platform_versions" / "tiktok_cover.png")
        },
        "linked_systems": {
            "content_pipeline": str(PROJECT_ROOT / "content-pipeline"),
            "character_system": str(CHARACTER_ROOT),
            "talking_avatar_pipeline": str(PROJECT_ROOT / "talking-avatar-pipeline")
        },
        "manual_review_required": [
            "Check Sakashia identity consistency",
            "Check text readability on phone",
            "Check platform UI safe zones",
            "Check that copy matches video content"
        ]
    }
    write_json(ROOT / "outputs" / "thumbnail_manifest.json", manifest)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Sakashia Japan thumbnail package.")
    parser.add_argument("topic", nargs="?", default="Why Japanese people never talk on trains")
    parser.add_argument("--key-message", default="Japan is quieter than you think")
    parser.add_argument("--platform", default="all", choices=["all", "youtube", "instagram", "tiktok"])
    parser.add_argument("--template-type", default=None)
    parser.add_argument("--avatar", type=Path, default=ROOT / "assets" / "sakashia_avatar.png")
    args = parser.parse_args()

    try:
        run(args.topic, args.key_message, args.platform, args.template_type, args.avatar)
    except Exception as exc:
        print(f"Thumbnail pipeline failed: {exc}", file=sys.stderr)
        return 1

    print(f"Generated thumbnail package: {ROOT}")
    print(f"Main thumbnail: {ROOT / 'outputs' / 'output_thumbnail.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
