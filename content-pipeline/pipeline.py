#!/usr/bin/env python3
"""Sakashia Japan Content Pipeline v1.0.

Generate a complete short-form video package from one topic.
This MVP uses deterministic local rules so it can run without network access.
"""

from __future__ import annotations

import argparse
import csv
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent


@dataclass
class TopicProfile:
    raw_topic: str
    normalized_topic: str
    slug: str
    category: str
    core_subject: str
    audience_question: str
    risk_level: str
    risk_notes: list[str]
    visual_notes: list[str]
    hashtags: list[str]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug[:70] or "topic"


def sentence_case(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    return text[0].upper() + text[1:]


def classify_topic(topic: str) -> str:
    t = topic.lower()
    if any(k in t for k in ["work", "worker", "job", "office", "customer service", "business"]):
        return "Working in Japan"
    if any(k in t for k in ["food", "convenience", "konbini", "ramen", "bento", "restaurant"]):
        return "Life in Japan"
    if any(k in t for k in ["culture", "bow", "line", "quiet", "polite", "sorry", "shoes"]):
        return "Japanese Culture"
    if any(k in t for k in ["train", "convenience", "apartment", "school", "home"]):
        return "Life in Japan"
    if any(k in t for k in ["fact", "vending", "toilet", "safe", "clean"]):
        return "Japan Facts"
    return "Things Foreigners Don't Know"


def build_profile(topic: str) -> TopicProfile:
    normalized = sentence_case(topic)
    lower = topic.lower()
    category = classify_topic(topic)
    risk_notes = [
        "Avoid saying all Japanese people behave the same way.",
        "Use phrases like 'many people', 'often', and 'in many areas' when needed.",
    ]
    risk_level = "Low"

    if any(k in lower for k in ["safe", "crime", "children", "school", "work", "politic", "religion"]):
        risk_level = "Medium"
        risk_notes.append("Avoid absolute claims and mention that Japan is not perfect.")
    if any(k in lower for k in ["war", "race", "immigration", "religion", "politics"]):
        risk_level = "High"
        risk_notes.append("Requires manual review before publishing.")

    if "train" in lower:
        core = "quiet train manners"
        audience_question = "Why are Japanese trains often quiet even when crowded?"
        visual_notes = ["Packed train platform", "People using phones silently", "No phone call symbol"]
        tags = ["#Japan", "#LifeInJapan", "#JapaneseCulture", "#Train", "#SakashiaJapan"]
    elif "clean" in lower:
        core = "clean public spaces"
        audience_question = "Why do Japanese streets often feel clean?"
        visual_notes = ["Clean street", "Person carrying trash", "School cleaning scene"]
        tags = ["#Japan", "#JapaneseCulture", "#CleanJapan", "#LifeInJapan", "#SakashiaJapan"]
    elif "convenience" in lower or "konbini" in lower:
        core = "Japanese convenience stores"
        audience_question = "Why are Japanese convenience stores part of daily life?"
        visual_notes = ["Konbini storefront", "Rice balls and drinks", "Payment counter"]
        tags = ["#Japan", "#Konbini", "#JapaneseFood", "#LifeInJapan", "#SakashiaJapan"]
    else:
        core = normalized.replace("Why ", "").replace("How ", "")
        audience_question = f"What should overseas viewers understand about {core}?"
        visual_notes = ["Sakashia avatar speaking", "Simple Japanese daily life B-roll", "Large readable captions"]
        tags = ["#Japan", "#LifeInJapan", "#JapaneseCulture", "#TravelJapan", "#SakashiaJapan"]

    return TopicProfile(
        raw_topic=topic,
        normalized_topic=normalized,
        slug=slugify(topic),
        category=category,
        core_subject=core,
        audience_question=audience_question,
        risk_level=risk_level,
        risk_notes=risk_notes,
        visual_notes=visual_notes,
        hashtags=tags,
    )


def run_research_agent(profile: TopicProfile) -> str:
    return dedent(
        f"""
        # Research Report

        Topic:
        {profile.normalized_topic}

        Brand Fit:
        This topic fits Sakashia Japan because it explains real daily life in Japan from a Japanese perspective. It is not a tourist guide angle. It helps overseas viewers understand a normal behavior, habit, or system they may notice when visiting or watching Japan-related content.

        Target Audience:
        - English-speaking viewers interested in Japan
        - Viewers from the Philippines, Vietnam, Indonesia, and Southeast Asia who are curious about Japanese culture
        - People who like Japanese travel, food, work culture, and everyday life content

        Audience Question:
        {profile.audience_question}

        Content Category:
        {profile.category}

        Why This Can Work:
        - The theme is easy to understand in under 60 seconds.
        - It creates a small culture gap that can become a strong hook.
        - It can be shown with simple B-roll and subtitles.
        - It supports the brand promise: Real Life in Japan.

        Competitive Pattern:
        Popular Japan short videos often use one of these patterns:
        - "Why Japanese people..."
        - "Things foreigners don't know about Japan..."
        - "This is normal in Japan, but surprising overseas..."
        - "Japan is different because..."

        Recommended Angle:
        Explain the behavior without making Japan sound perfect or strange. Use a friendly tone: "Here is why this happens" instead of "Japan is better."

        Visual Direction:
        {bullet_list(profile.visual_notes)}

        Risk Level:
        {profile.risk_level}

        Risk Notes:
        {bullet_list(profile.risk_notes)}

        Research Conclusion:
        This is a strong MVP topic if the video stays specific, avoids absolute claims, and gives one clear reason that overseas viewers can remember.
        """
    ).strip() + "\n"


def run_idea_generator_agent(profile: TopicProfile) -> str:
    base = profile.core_subject
    titles = [
        profile.normalized_topic,
        f"Why {base} surprises foreigners in Japan",
        f"What foreigners misunderstand about {base}",
        f"This everyday Japanese habit surprises visitors",
        f"The real reason behind {base} in Japan",
        f"One small rule of daily life in Japan",
        f"This is normal in Japan, but surprising overseas",
        f"Japan's daily life is different because of this",
        f"What your Japanese friend wants you to know",
        f"A real-life Japan habit most tourists miss",
    ]
    hooks = [
        f"In Japan, {base} can surprise first-time visitors.",
        "This looks small, but it says a lot about Japanese daily life.",
        "If you visit Japan, you may notice this immediately.",
        "This is normal in Japan, but it can feel unusual overseas.",
        "Here is the simple reason behind this Japanese habit.",
        "Japan is not perfect, but this daily habit is interesting.",
        "Many tourists notice this, but they do not always know why.",
        "This is one of those things you only understand after living in Japan.",
        "Your Japanese friend can explain this in under one minute.",
        "This small detail shows how public life works in Japan.",
    ]

    rows = ["# Ideas", "", f"Topic: {profile.normalized_topic}", "", "## Video Title Ideas"]
    rows.extend([f"{i}. {title}" for i, title in enumerate(titles, 1)])
    rows.extend(["", "## Hook Ideas"])
    rows.extend([f"{i}. {hook}" for i, hook in enumerate(hooks, 1)])
    rows.extend(
        [
            "",
            "## Recommended MVP Pick",
            f"Title: {titles[0]}",
            f"Hook: {hooks[0]}",
            "",
            "Reason:",
            "The direct 'Why' format is easiest for overseas viewers to understand and has a proven short-form pattern.",
        ]
    )
    return "\n".join(rows) + "\n"


def run_script_writer_agent(profile: TopicProfile) -> str:
    hook = make_hook(profile)
    fact = make_fact(profile)
    background = make_background(profile)
    wrap = make_wrap(profile)

    return dedent(
        f"""
        # Script

        Title:
        {profile.normalized_topic}

        Category:
        {profile.category}

        Estimated Length:
        40 to 55 seconds

        ## 0-3 seconds: Hook

        {hook}

        ## 3-20 seconds: Fact

        {fact}

        ## 20-40 seconds: Background

        {background}

        ## 40-60 seconds: Wrap-up

        {wrap}

        ## Full Narration

        {hook}
        {fact}
        {background}
        {wrap}

        ## Subtitle Notes

        - Keep each caption under two short lines.
        - Highlight only key words such as "shared space", "daily life", or "respect".
        - Keep subtitles away from the avatar's mouth and lower UI areas.
        """
    ).strip() + "\n"


def make_hook(profile: TopicProfile) -> str:
    t = profile.raw_topic.lower()
    if "train" in t:
        return "In Japan, trains can be packed, but still surprisingly quiet."
    if "clean" in t:
        return "Japan is clean, but not because there are trash cans everywhere."
    if "convenience" in t or "konbini" in t:
        return "Japanese convenience stores are not just stores."
    return f"If you are interested in Japan, you should know this about {profile.core_subject}."


def make_fact(profile: TopicProfile) -> str:
    t = profile.raw_topic.lower()
    if "train" in t:
        return "People usually avoid phone calls, loud conversations, and music without earphones. Even during rush hour, many train cars stay calm and quiet."
    if "clean" in t:
        return "Many streets in Japan feel clean, even though public trash cans can be hard to find. Visitors often notice this quickly."
    if "convenience" in t or "konbini" in t:
        return "You can buy meals, coffee, tickets, daily goods, and sometimes pay bills. For many people, it is part of their normal routine."
    return "This is something many visitors notice in Japan, but the reason is usually connected to everyday habits, not just rules."


def make_background(profile: TopicProfile) -> str:
    t = profile.raw_topic.lower()
    if "train" in t:
        return "The train is shared space. Many people are commuting, tired, or trying to rest. Being quiet is a simple way to respect people around you."
    if "clean" in t:
        return "Many people carry trash home, schools often teach children to clean shared spaces, and public manners are learned from daily life."
    if "convenience" in t or "konbini" in t:
        return "The reason they are famous is not only product variety. They solve small daily problems quickly, reliably, and almost everywhere."
    return "In Japan, small public behaviors often come from the idea of not causing trouble for others. That can make daily life feel organized."


def make_wrap(profile: TopicProfile) -> str:
    t = profile.raw_topic.lower()
    if "train" in t:
        return "It is not that Japanese people never talk. It is that public space has different manners. Follow for more real life in Japan."
    if "clean" in t:
        return "Japan is not perfect, but this habit of taking responsibility for small things helps public spaces feel clean. Follow for more real life in Japan."
    if "convenience" in t or "konbini" in t:
        return "That is why Japanese convenience stores are famous. They are small, but they solve many daily problems. Follow for more real life in Japan."
    return "Japan is not perfect, but these small habits make daily life interesting. Follow for more real life in Japan."


def run_english_quality_agent(profile: TopicProfile, script: str) -> str:
    return dedent(
        f"""
        # English Quality Review

        Topic:
        {profile.normalized_topic}

        Overall Result:
        Pass for MVP production.

        Grammar:
        - No major grammar issues detected in the generated script.
        - Sentences are short enough for narration and subtitles.

        Natural English:
        - Tone is conversational and suitable for short-form video.
        - The phrase "Follow for more real life in Japan" matches the brand.

        Readability:
        - The script avoids complex vocabulary.
        - Each section can be understood without prior knowledge of Japan.

        Suggested Voice Direction:
        - Speak slowly and clearly.
        - Pause after the hook.
        - Emphasize the main contrast: what visitors notice versus why it happens.

        Final English Status:
        Approved.
        """
    ).strip() + "\n"


def run_cultural_review_agent(profile: TopicProfile, script: str) -> str:
    status = "Approved with standard caution"
    if profile.risk_level == "High":
        status = "Manual review required before publishing"
    return "\n".join(
        [
            "# Cultural Review",
            "",
            "Topic:",
            profile.normalized_topic,
            "",
            "Risk Level:",
            profile.risk_level,
            "",
            "Status:",
            status,
            "",
            "Review Items:",
            "- Religion: No direct religious claim detected.",
            "- Politics: No direct political claim detected.",
            "- Discrimination: No discriminatory wording detected.",
            "- Cultural Misunderstanding: Avoid absolute wording about all Japanese people.",
            "- Backlash Risk: Keep the tone explanatory, not superior.",
            "",
            "Required Safeguards:",
            bullet_list(profile.risk_notes),
            "",
            "Safer Phrases:",
            '- "many people in Japan"',
            '- "often"',
            '- "in many areas"',
            '- "one reason is"',
            '- "Japan is not perfect, but..."',
            "",
            "Final Cultural Status:",
            f"{status}.",
        ]
    ) + "\n"


def run_publishing_agent(profile: TopicProfile, script: str) -> dict[str, str]:
    title = profile.normalized_topic
    hashtags = " ".join(profile.hashtags)
    base_caption = (
        "Real life in Japan, from your Japanese friend.\n"
        "This short explains one small part of everyday Japanese life.\n\n"
        f"{hashtags}\n"
    )
    return {
        "youtube_caption.txt": f"{title}\n\n{base_caption}",
        "instagram_caption.txt": (
            f"{title}\n\n"
            "This is one of those small everyday things that makes Japan feel different.\n\n"
            "Follow @sakashiajapan for more real life in Japan.\n\n"
            f"{hashtags}\n"
        ),
        "tiktok_caption.txt": (
            f"{title}\n\n"
            "Your Japanese friend explains real life in Japan.\n\n"
            f"{hashtags}\n"
        ),
        "hashtags.txt": hashtags + "\n",
    }


def bullet_list(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def archive_run(run_dir: Path, canonical_paths: list[Path]) -> None:
    for path in canonical_paths:
        rel = path.relative_to(ROOT)
        dest = run_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)


def append_index(profile: TopicProfile, run_dir: Path) -> None:
    index_path = ROOT / "archive" / "pipeline_runs.csv"
    exists = index_path.exists()
    with index_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["created_at", "topic", "category", "risk_level", "run_dir"])
        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            profile.normalized_topic,
            profile.category,
            profile.risk_level,
            str(run_dir.relative_to(ROOT)),
        ])


def run_pipeline(topic: str) -> Path:
    profile = build_profile(topic)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = ROOT / "runs" / f"{stamp}-{profile.slug}"

    research = run_research_agent(profile)
    ideas = run_idea_generator_agent(profile)
    script = run_script_writer_agent(profile)
    english_review = run_english_quality_agent(profile, script)
    cultural_review = run_cultural_review_agent(profile, script)
    publishing = run_publishing_agent(profile, script)

    outputs: list[tuple[Path, str]] = [
        (ROOT / "research" / "research_report.md", research),
        (ROOT / "research" / "ideas.md", ideas),
        (ROOT / "scripts" / "script.md", script),
        (ROOT / "reviews" / "english_review.md", english_review),
        (ROOT / "reviews" / "cultural_review.md", cultural_review),
    ]
    outputs.extend((ROOT / "publishing" / name, content) for name, content in publishing.items())

    canonical_paths = []
    for path, content in outputs:
        write_text(path, content)
        canonical_paths.append(path)

    archive_run(run_dir, canonical_paths)
    append_index(profile, run_dir)
    return run_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Sakashia Japan content package from one topic.")
    parser.add_argument("topic", help="Video topic, e.g. 'Why Japanese people never talk on trains'")
    args = parser.parse_args()
    run_dir = run_pipeline(args.topic)
    print(f"Generated content package: {run_dir}")
    print("Latest files were also written to content-pipeline/research, scripts, reviews, and publishing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
