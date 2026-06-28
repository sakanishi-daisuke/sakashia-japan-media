#!/usr/bin/env python3
"""Sakashia Japan Talking Avatar Pipeline v1.0.

MVP pipeline:
1. Parse English script
2. Generate local voiceover with macOS say
3. Select Sakashia avatar asset
4. Generate SRT and ASS subtitles
5. Generate scene plan
6. Render vertical MP4 with Swift/AVFoundation
7. Write manifest and QA report
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import wave
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
CHARACTER_ROOT = PROJECT_ROOT / "character-system"


@dataclass
class Cue:
    index: int
    start: float
    end: float
    text: str
    section: str


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def run_cmd(cmd: list[str], log_path: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(cmd, text=True, capture_output=True, env=env)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(f"$ {' '.join(cmd)}\n")
        if result.stdout:
            f.write(result.stdout + "\n")
        if result.stderr:
            f.write(result.stderr + "\n")
        f.write(f"exit={result.returncode}\n\n")
    return result


def clean_text(text: str) -> str:
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"^\s*[-*]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_markdown_script(path: Path) -> dict[str, str]:
    raw = clean_text(path.read_text(encoding="utf-8"))
    title = path.stem.replace("_", " ").title()
    title_match = re.search(r"^#\s+(.+)$", raw, flags=re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
    else:
        title_block = re.search(r"Title:\s*\n+(.+)", raw, flags=re.IGNORECASE)
        if title_block:
            title = title_block.group(1).strip()

    sections = {"hook": "", "body": "", "closing": "", "cta": ""}

    current = None
    bucket: dict[str, list[str]] = {k: [] for k in sections}
    for line in raw.splitlines():
        stripped = line.strip()
        lower = stripped.lower()
        if not stripped or stripped.startswith("# Script") or stripped == title:
            continue
        if "0-3" in lower or lower in {"## hook", "hook"} or lower.endswith(": hook"):
            current = "hook"
            continue
        if "3-20" in lower or "20-40" in lower or lower in {"## body", "body", "fact", "background"}:
            current = "body"
            continue
        if "40-60" in lower or lower in {"## closing", "closing", "wrap-up"}:
            current = "closing"
            continue
        if lower in {"## cta", "cta"}:
            current = "cta"
            continue
        if stripped.startswith("#") or stripped in {"Title:", "Category:", "Estimated Length:", "## Full Narration", "## Subtitle Notes"}:
            current = None if stripped == "## Subtitle Notes" else current
            continue
        if current:
            bucket[current].append(stripped)

    sections = {k: " ".join(v).strip() for k, v in bucket.items()}
    if not any(sections.values()):
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip() and not p.startswith("#")]
        body_text = " ".join(paragraphs)
        sections["body"] = body_text

    if not sections["cta"] and "follow for more real life in japan" in raw.lower():
        sections["cta"] = "Follow for more real life in Japan."

    return {"title": title, **sections}


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def optimize_sentence(sentence: str, max_words: int = 16) -> list[str]:
    words = sentence.split()
    if len(words) <= max_words:
        return [sentence]
    chunks = []
    current: list[str] = []
    for word in words:
        current.append(word)
        if len(current) >= max_words and word.endswith((",", ";", ":")):
            chunks.append(" ".join(current).rstrip(",;:") + ".")
            current = []
        elif len(current) >= max_words:
            chunks.append(" ".join(current).rstrip(",;:") + ".")
            current = []
    if current:
        text = " ".join(current)
        if not re.search(r"[.!?]$", text):
            text += "."
        chunks.append(text)
    return chunks


def parse_script(input_path: Path, settings: dict[str, Any]) -> dict[str, Any]:
    sections = parse_markdown_script(input_path)
    cue_candidates: list[dict[str, str]] = []
    for section_name in ["hook", "body", "closing", "cta"]:
        for sentence in split_sentences(sections.get(section_name, "")):
            for optimized in optimize_sentence(sentence):
                cue_candidates.append({"section": section_name, "text": optimized})

    if not cue_candidates:
        raise ValueError("No narration text found in script input.")

    narration = " ".join(item["text"] for item in cue_candidates)
    words = len(re.findall(r"\b[\w']+\b", narration))
    estimated_duration = max(
        settings["min_duration_sec"],
        min(settings["max_duration_sec"], words / (settings["speaking_speed_wpm"] / 60.0) + 2.0),
    )

    parsed = {
        "title": sections["title"],
        "source_file": str(input_path),
        "narration": narration,
        "word_count": words,
        "estimated_duration_sec": round(estimated_duration, 2),
        "segments": [
            {
                "index": i + 1,
                "section": item["section"],
                "text": item["text"],
                "word_count": len(re.findall(r"\b[\w']+\b", item["text"])),
            }
            for i, item in enumerate(cue_candidates)
        ],
        "optimization_notes": [
            "Long sentences were split into narration-friendly chunks.",
            "Subtitle cues are generated from optimized narration segments.",
            "Manual review is still required before publishing.",
        ],
    }
    write_json(ROOT / "scripts" / "script_parsed.json", parsed)
    return parsed


def generate_voice(parsed: dict[str, Any], settings: dict[str, Any], log_path: Path) -> dict[str, Any]:
    voice_dir = ROOT / "voice"
    aiff_path = voice_dir / "voiceover.aiff"
    wav_path = voice_dir / "voiceover.wav"
    voice = settings["voice_style"]["preferred_macos_voice"]
    wpm = str(settings["speaking_speed_wpm"])
    narration = parsed["narration"]

    say = shutil.which("say")
    afconvert = shutil.which("afconvert")
    if not say:
        raise RuntimeError("macOS say command not found. Voice generation failed.")
    if not afconvert:
        raise RuntimeError("afconvert command not found. WAV conversion failed.")

    result = run_cmd([say, "-v", voice, "-r", wpm, "-o", str(aiff_path), narration], log_path)
    if result.returncode != 0:
        fallback_voice = "Alex"
        result = run_cmd([say, "-v", fallback_voice, "-r", wpm, "-o", str(aiff_path), narration], log_path)
        if result.returncode != 0:
            raise RuntimeError("Voice generation failed after retry.")
        voice = fallback_voice

    result = run_cmd([afconvert, "-f", "WAVE", "-d", "LEI16", str(aiff_path), str(wav_path)], log_path)
    if result.returncode != 0:
        raise RuntimeError("Audio conversion to WAV failed.")

    duration = read_wav_duration(wav_path)
    status = "generated"
    notes = [
        "Generated locally with macOS say.",
        "Replace this module with a premium TTS provider for production voice quality.",
    ]
    if duration <= 0.1:
        duration = max(12.0, float(parsed["estimated_duration_sec"]))
        create_silent_wav(wav_path, duration)
        status = "placeholder_silence"
        notes = [
            "macOS say returned a zero-duration audio file in this environment.",
            "A silent WAV placeholder was generated so subtitles, timing, scene planning, and downstream render jobs remain usable.",
            "Replace voice/voiceover.wav with a real TTS export before publishing.",
        ]
    metadata = {
        "voice_file": str(wav_path),
        "intermediate_file": str(aiff_path),
        "voice": voice,
        "language": settings["voice_style"]["language"],
        "gender": settings["voice_style"]["gender"],
        "speaking_speed_wpm": settings["speaking_speed_wpm"],
        "duration_sec": round(duration, 2),
        "status": status,
        "notes": notes,
    }
    write_json(voice_dir / "voice_metadata.json", metadata)
    return metadata


def read_wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def create_silent_wav(path: Path, duration: float, sample_rate: int = 22050) -> None:
    frames = int(duration * sample_rate)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        chunk = b"\x00\x00" * min(sample_rate, frames)
        remaining = frames
        while remaining > 0:
            count = min(sample_rate, remaining)
            wf.writeframes(b"\x00\x00" * count)
            remaining -= count


def build_cues(parsed: dict[str, Any], duration: float) -> list[Cue]:
    segments = parsed["segments"]
    weights = [max(1, seg["word_count"]) for seg in segments]
    total = sum(weights)
    cursor = 0.0
    cues: list[Cue] = []
    for i, seg in enumerate(segments, 1):
        seg_duration = max(1.4, duration * weights[i - 1] / total)
        if i == len(segments):
            end = duration
        else:
            end = min(duration, cursor + seg_duration)
        cues.append(Cue(i, cursor, end, seg["text"], seg["section"]))
        cursor = end
    return cues


def format_srt_time(seconds: float) -> str:
    milliseconds = int(round((seconds - int(seconds)) * 1000))
    whole = int(seconds)
    h = whole // 3600
    m = (whole % 3600) // 60
    s = whole % 60
    return f"{h:02}:{m:02}:{s:02},{milliseconds:03}"


def format_ass_time(seconds: float) -> str:
    centiseconds = int(round((seconds - int(seconds)) * 100))
    whole = int(seconds)
    h = whole // 3600
    m = (whole % 3600) // 60
    s = whole % 60
    return f"{h}:{m:02}:{s:02}.{centiseconds:02}"


def wrap_caption(text: str, max_chars: int, max_lines: int) -> str:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        compact = " ".join(lines)
        lines = [compact[:max_chars].rstrip(), compact[max_chars : max_chars * 2].strip()]
    return "\n".join(lines[:max_lines])


def generate_subtitles(cues: list[Cue], settings: dict[str, Any]) -> dict[str, str]:
    subtitle_dir = ROOT / "subtitles"
    max_chars = settings["subtitle_style"]["max_chars_per_line"]
    max_lines = settings["subtitle_style"]["max_lines"]
    srt_parts = []
    ass_dialogues = []
    cue_json = []

    for cue in cues:
        wrapped = wrap_caption(cue.text, max_chars, max_lines)
        srt_parts.append(
            f"{cue.index}\n{format_srt_time(cue.start)} --> {format_srt_time(cue.end)}\n{wrapped}\n"
        )
        ass_text = wrapped.replace("\n", r"\N")
        ass_dialogues.append(
            f"Dialogue: 0,{format_ass_time(cue.start)},{format_ass_time(cue.end)},Default,,0,0,0,,{ass_text}"
        )
        cue_json.append(
            {
                "index": cue.index,
                "start": round(cue.start, 3),
                "end": round(cue.end, 3),
                "text": cue.text,
                "wrapped_text": wrapped,
                "section": cue.section,
            }
        )

    srt_path = subtitle_dir / "subtitles.srt"
    ass_path = subtitle_dir / "subtitles_ass.ass"
    cues_path = subtitle_dir / "subtitle_cues.json"

    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,1,0,0,0,100,100,0,0,3,2,0,2,80,80,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    write_text(srt_path, "\n".join(srt_parts))
    write_text(ass_path, ass_header + "\n".join(ass_dialogues) + "\n")
    write_json(cues_path, {"cues": cue_json})
    return {"srt": str(srt_path), "ass": str(ass_path), "cues_json": str(cues_path)}


def select_avatar(mode: str) -> dict[str, Any]:
    avatar_dir = ROOT / "avatar"
    if mode == "realistic":
        source = CHARACTER_ROOT / "references" / "source_photos" / "source_photo_IMG_1438.jpeg"
        route = "realistic_avatar_mode"
        notes = "MVP realistic mode uses a source photo. For production, replace with approved photoreal talking-avatar base image."
    else:
        source = CHARACTER_ROOT / "references" / "anime_references" / "sakashia_anime_reference_2026-06-19.png"
        route = "anime_avatar_mode"
        notes = "MVP anime mode uses the approved anime reference image."

    if not source.exists():
        raise FileNotFoundError(f"Avatar source not found: {source}")

    suffix = source.suffix.lower()
    selected_path = avatar_dir / f"selected_avatar{suffix}"
    shutil.copy2(source, selected_path)
    selected = {
        "avatar_mode": route,
        "source": str(source),
        "selected_avatar": str(selected_path),
        "character_bible": str(CHARACTER_ROOT / "docs" / "character_bible.md"),
        "consistency_checklist": str(CHARACTER_ROOT / "docs" / "consistency_checklist.md"),
        "status": "selected",
        "notes": notes,
    }
    write_json(avatar_dir / "selected_avatar.json", selected)
    return selected


def generate_scene_plan(parsed: dict[str, Any], cues: list[Cue], mode: str) -> str:
    title = parsed["title"]
    rows = [
        "# Scene Plan",
        "",
        f"Title: {title}",
        f"Mode: {'Talking Avatar + Scene Support' if mode == 'scene-support' else 'Simple Talking Avatar'}",
        "",
        "## Timeline",
        "",
        "| Scene | Time | Section | Avatar | B-roll / Support Visual | On-screen Text |",
        "|---:|---|---|---|---|---|",
    ]

    for cue in cues:
        start = f"{cue.start:04.1f}s"
        end = f"{cue.end:04.1f}s"
        section = cue.section.title()
        if mode == "scene-support" and cue.section in {"body", "closing"} and cue.index % 2 == 0:
            avatar = "Small side avatar or brief cutaway"
            support = suggest_broll(cue.text)
        else:
            avatar = "Main talking avatar"
            support = "Simple branded background"
        text = short_overlay_text(cue.text)
        rows.append(f"| {cue.index} | {start}-{end} | {section} | {avatar} | {support} | {text} |")

    rows.extend(
        [
            "",
            "## B-roll Guidance",
            "",
            "- Keep B-roll realistic and everyday, not tourist-postcard style.",
            "- Use Japanese daily-life visuals: train, street, convenience store, home entrance, shop counter, or simple city scenes.",
            "- Do not use sensitive footage of strangers' faces without permission.",
            "- Keep avatar identity consistent when returning from B-roll.",
            "",
            "## Manual Edit Notes",
            "",
            "- MVP video is generated as a talking-avatar base.",
            "- For Mode B, insert suggested B-roll manually or connect a B-roll automation module later.",
        ]
    )
    content = "\n".join(rows) + "\n"
    write_text(ROOT / "scenes" / "scene_plan.md", content)
    return content


def suggest_broll(text: str) -> str:
    lower = text.lower()
    if "train" in lower or "commuting" in lower:
        return "Japanese train interior, platform line, quiet passengers"
    if "trash" in lower or "clean" in lower:
        return "Clean street, person carrying small trash bag, school cleaning"
    if "convenience" in lower or "store" in lower:
        return "Japanese convenience store shelves, rice balls, coffee machine"
    if "home" in lower or "shoes" in lower:
        return "Japanese genkan entrance, neatly placed shoes"
    return "Relevant Japanese daily-life B-roll"


def short_overlay_text(text: str) -> str:
    words = re.findall(r"[A-Za-z']+", text)
    if len(words) <= 4:
        return " ".join(words).upper()
    return " ".join(words[:4]).upper()


def render_video(
    parsed: dict[str, Any],
    voice: dict[str, Any],
    avatar: dict[str, Any],
    settings: dict[str, Any],
    log_path: Path,
) -> dict[str, str]:
    tool = ROOT / "tools" / "render_vertical_video.swift"
    if not tool.exists():
        raise FileNotFoundError(f"Swift render tool not found: {tool}")
    swift = shutil.which("swift")
    if not swift:
        raise RuntimeError("swift command not found. Video rendering failed.")
    swift_cache = ROOT / "logs" / "swift_module_cache"
    swift_cache.mkdir(parents=True, exist_ok=True)
    swift_env = dict(**os.environ)
    swift_env["CLANG_MODULE_CACHE_PATH"] = str(swift_cache)
    swift_env["SWIFT_MODULECACHE_PATH"] = str(swift_cache)

    render_input = {
        "title": parsed["title"],
        "duration_sec": voice["duration_sec"],
        "width": settings["resolution"]["width"],
        "height": settings["resolution"]["height"],
        "fps": settings["fps"],
        "subtitle_style": settings["subtitle_style"],
        "rendering": settings["rendering"],
        "cues_file": str(ROOT / "subtitles" / "subtitle_cues.json"),
        "avatar_file": avatar["selected_avatar"],
        "audio_file": voice["voice_file"],
        "brand": load_json(ROOT / "config" / "brand_settings.json"),
    }
    render_input_path = ROOT / "output" / "render_input.json"
    write_json(render_input_path, render_input)

    avatar_video = ROOT / "output" / "avatar_talking_video.mp4"
    burned_video = ROOT / "subtitles" / "subtitles_burned_video.mp4"
    preview_video = ROOT / "subtitles" / "subtitles_preview.mp4"
    final_video = ROOT / "output" / "final_video.mp4"

    commands = [
        [swift, str(tool), str(render_input_path), str(avatar_video), "false"],
        [swift, str(tool), str(render_input_path), str(burned_video), "true"],
    ]
    render_errors = []
    for cmd in commands:
        result = run_cmd(cmd, log_path, env=swift_env)
        if result.returncode != 0:
            render_errors.append(result.stderr.strip() or "Swift video rendering failed.")
            break

    if render_errors:
        job = {
            "status": "needs_external_renderer",
            "reason": render_errors[-1][-2000:],
            "recommended_tools": [
                "ffmpeg",
                "HeyGen",
                "D-ID",
                "Runway",
                "CapCut manual assembly"
            ],
            "inputs": {
                "avatar": avatar["selected_avatar"],
                "voiceover": voice["voice_file"],
                "subtitles_srt": str(ROOT / "subtitles" / "subtitles.srt"),
                "subtitle_cues": str(ROOT / "subtitles" / "subtitle_cues.json"),
                "scene_plan": str(ROOT / "scenes" / "scene_plan.md")
            },
            "required_outputs": {
                "avatar_talking_video": str(avatar_video),
                "subtitles_burned_video": str(burned_video),
                "subtitles_preview": str(preview_video),
                "final_video": str(final_video)
            },
            "ffmpeg_reference_command": "ffmpeg -loop 1 -i avatar.png -i voiceover.wav -vf scale=1080:1920,subtitles=subtitles.srt -shortest final_video.mp4"
        }
        write_json(ROOT / "output" / "external_render_job.json", job)
        write_text(
            ROOT / "output" / "final_video.mp4.RENDER_REQUIRED.txt",
            "MP4 rendering could not be completed in this environment. See external_render_job.json and reports/production_report.md.\n",
        )
        return {
            "avatar_talking_video": str(avatar_video),
            "subtitles_burned_video": str(burned_video),
            "subtitles_preview": str(preview_video),
            "final_video": str(final_video),
            "render_status": "needs_external_renderer",
            "external_render_job": str(ROOT / "output" / "external_render_job.json"),
            "render_error": render_errors[-1][-2000:],
        }

    shutil.copy2(burned_video, final_video)
    shutil.copy2(burned_video, preview_video)
    return {
        "avatar_talking_video": str(avatar_video),
        "subtitles_burned_video": str(burned_video),
        "subtitles_preview": str(preview_video),
        "final_video": str(final_video),
        "render_status": "generated",
    }


def write_manifest(
    parsed: dict[str, Any],
    voice: dict[str, Any],
    avatar: dict[str, Any],
    subtitles: dict[str, str],
    videos: dict[str, str],
    settings: dict[str, Any],
    mode: str,
) -> dict[str, Any]:
    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "project": "Sakashia Japan",
        "pipeline": "Talking Avatar Pipeline v1.0",
        "mode": mode,
        "input_script": parsed["source_file"],
        "title": parsed["title"],
        "duration_sec": voice["duration_sec"],
        "resolution": settings["resolution"],
        "voice": voice,
        "avatar": avatar,
        "subtitles": subtitles,
        "videos": videos,
        "scene_plan": str(ROOT / "scenes" / "scene_plan.md"),
        "production_report": str(ROOT / "reports" / "production_report.md"),
        "known_mvp_limitations": [
            "MVP uses static avatar rendering rather than AI lip-sync.",
            "B-roll insertion is planned in scene_plan.md but not auto-inserted.",
            "Manual review is required before publishing.",
        ],
    }
    write_json(ROOT / "output" / "asset_manifest.json", manifest)
    return manifest


def write_report(manifest: dict[str, Any], parsed: dict[str, Any], settings: dict[str, Any]) -> None:
    duration = manifest["duration_sec"]
    max_duration = settings["max_duration_sec"]
    warnings = []
    if duration > max_duration:
        warnings.append(f"Duration exceeds max target: {duration:.1f}s > {max_duration}s.")
    if parsed["word_count"] > 145:
        warnings.append("Script may be too dense for a 60-second short.")
    warnings.append("Lip-sync is MVP static-avatar rendering. Use a dedicated lip-sync provider for production-grade mouth movement.")

    render_status = manifest["videos"].get("render_status", "unknown")
    render_line = "PASS" if render_status == "generated" else "NEEDS EXTERNAL RENDERER"
    voice_line = "PASS" if manifest["voice"]["status"] == "generated" else "PLACEHOLDER"
    report = [
        "# Production Report",
        "",
        f"Created At: {manifest['created_at']}",
        f"Title: {manifest['title']}",
        f"Mode: {manifest['mode']}",
        f"Duration: {duration:.2f} sec",
        f"Resolution: {manifest['resolution']['width']}x{manifest['resolution']['height']}",
        "",
        "## Output Files",
        "",
        f"- Final video: `{manifest['videos']['final_video']}`",
        f"- Voiceover: `{manifest['voice']['voice_file']}`",
        f"- SRT subtitles: `{manifest['subtitles']['srt']}`",
        f"- ASS subtitles: `{manifest['subtitles']['ass']}`",
        f"- Burned subtitle video: `{manifest['videos']['subtitles_burned_video']}`",
        f"- Avatar talking video: `{manifest['videos']['avatar_talking_video']}`",
        f"- Scene plan: `{manifest['scene_plan']}`",
        f"- Asset manifest: `{ROOT / 'output' / 'asset_manifest.json'}`",
        "",
        "## QA Checklist",
        "",
        f"- Voice generated: {voice_line}",
        "- Subtitle file generated: PASS",
        f"- Vertical MP4 generated: {render_line}",
        f"- 1080x1920 target: {'PASS' if render_status == 'generated' else 'PENDING'}",
        "- Avatar selected from Character System: PASS",
        "- Brand consistency requires manual visual review: CHECK MANUALLY",
        "- Lip-sync naturalness: MVP LIMITATION",
        "- Subtitle timing: CHECK MANUALLY",
        "",
        "## Warnings",
        "",
    ]
    report.extend([f"- {warning}" for warning in warnings] or ["- None"])
    if render_status != "generated":
        report.extend(
            [
                "",
                "## Render Status",
                "",
                "MP4 rendering did not complete in the current environment.",
                f"External render job: `{manifest['videos'].get('external_render_job')}`",
                "",
                "The pipeline still generated the script parse, voice placeholder, subtitle files, avatar selection, scene plan, manifest, and QA report.",
            ]
        )
    report.extend(
        [
            "",
            "## Error Policy",
            "",
            "- Voice generation failure: retry with fallback macOS voice, then stop with log.",
            "- Lip-sync/video render failure: stop and inspect `logs/pipeline.log`.",
            "- Subtitle timing drift: regenerate cues from actual voice duration.",
            "- Avatar load failure: stop and restore missing Character System asset.",
            "- Resolution mismatch: reject output and rerender.",
            "- Duration over 60 seconds: shorten script or increase speaking speed only after review.",
            "- Text too long: split script into shorter cue segments.",
            "- Identity drift: reject avatar source and return to Character Bible.",
        ]
    )
    write_text(ROOT / "reports" / "production_report.md", "\n".join(report) + "\n")


def run_pipeline(input_path: Path, avatar_mode: str, mode: str) -> None:
    settings = load_json(ROOT / "config" / "default_settings.json")
    settings["avatar_mode"] = "realistic_avatar_mode" if avatar_mode == "realistic" else "anime_avatar_mode"
    settings["operation_mode"] = "talking_avatar_scene_support" if mode == "scene-support" else "simple_talking_avatar"
    log_path = ROOT / "logs" / "pipeline.log"
    write_text(log_path, f"Talking Avatar Pipeline run started: {datetime.now().isoformat(timespec='seconds')}\n\n")

    parsed = parse_script(input_path, settings)
    voice = generate_voice(parsed, settings["voice_style"] | settings, log_path)
    cues = build_cues(parsed, float(voice["duration_sec"]))
    subtitles = generate_subtitles(cues, settings)
    avatar = select_avatar(avatar_mode)
    generate_scene_plan(parsed, cues, mode)
    videos = render_video(parsed, voice, avatar, settings, log_path)
    manifest = write_manifest(parsed, voice, avatar, subtitles, videos, settings, mode)
    write_report(manifest, parsed, settings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Sakashia Japan talking-avatar short video package.")
    parser.add_argument("script", type=Path, help="Markdown or text script input file.")
    parser.add_argument("--avatar-mode", choices=["anime", "realistic"], default="anime")
    parser.add_argument("--mode", choices=["simple", "scene-support"], default="simple")
    args = parser.parse_args()

    if not args.script.exists():
        print(f"Script input not found: {args.script}", file=sys.stderr)
        return 1

    try:
        run_pipeline(args.script.resolve(), args.avatar_mode, args.mode)
    except Exception as exc:
        write_text(ROOT / "reports" / "production_report.md", f"# Production Report\n\nFAILED: {exc}\n")
        print(f"Pipeline failed: {exc}", file=sys.stderr)
        return 1

    manifest_path = ROOT / "output" / "asset_manifest.json"
    render_status = "unknown"
    if manifest_path.exists():
        render_status = load_json(manifest_path).get("videos", {}).get("render_status", "unknown")
    if render_status == "generated":
        print(f"Generated final video: {ROOT / 'output' / 'final_video.mp4'}")
    else:
        print(f"Generated production package. MP4 render status: {render_status}")
        print(f"External render job: {ROOT / 'output' / 'external_render_job.json'}")
    print(f"Generated production report: {ROOT / 'reports' / 'production_report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
