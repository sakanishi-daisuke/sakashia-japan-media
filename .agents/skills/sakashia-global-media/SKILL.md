---
name: sakashia-global-media
description: Operate the Sakashia Japan global media system across strategy, current research, video concepts, English short scripts, country localization, cultural and factual review, character and avatar consistency, talking-avatar production, thumbnails, publishing packages, analytics, tool selection, monetization, and overseas expansion. Use for any Sakashia Japan planning or production request, including requests mentioning Japan content, Shorts, TikTok, Reels, HeyGen, avatars, scripts, B-roll, captions, thumbnails, overseas audiences, localization, KPI review, plugins, tools, or content pipelines in this workspace.
---

# Sakashia Global Media

Operate Sakashia Japan as a measurable global media business. Use existing workspace artifacts as sources of truth, complete executable work when possible, and leave explicit manual actions only for login, consent, payment, publishing, or final approval.

## Route The Request

Read only the references needed for the task:

- Strategy, priorities, market expansion, monetization: `../../../00_戦略/BRAND_STRATEGY.md` and `../../../06_海外展開/GLOBAL_EXPANSION_MASTER_PLAN.md`
- Tools, plugins, APIs, automation: `../../../06_海外展開/TOOL_PLUGIN_STACK.md` and `../../../external-tools-integration/docs/`
- Reusable agent prompts: `../../../06_海外展開/AGENT_SKILL_PROMPTS.md`
- Character or image consistency: `../../../character-system/docs/character_bible.md`, `visual_spec.md`, `prompt_master.md`, and `consistency_checklist.md`
- Topic research through publishing copy: `../../../content-pipeline/README.md` and its latest run artifacts
- Talking avatar or video: `../../../talking-avatar-pipeline/README.md`, `../../../character-system/docs/avatar_pipeline_spec.md`, and current HeyGen official documentation
- Thumbnail or cover: `../../../thumbnail-system/README.md` and `../../../character-system/docs/thumbnail_prompt_pack.md`
- Analytics: `../../../05_分析/POSTING_LOG.csv`, `../../../05_分析/WEEKLY_REVIEW_TEMPLATE.md`, and the analytics prompt in the prompt library

Do not load every document by default.

## Core Workflow

1. Identify the root bottleneck and current project phase.
2. Inspect existing artifacts before creating new ones.
3. Define the target audience, platform, language, and measurable objective.
4. Research changing or factual claims using current authoritative primary sources.
5. Generate the concept and script from verified facts.
6. Review English, cultural framing, rights, privacy, and brand consistency.
7. Build the production package using the approved character, voice, subtitle, B-roll, and cover rules.
8. Verify technical output and visual quality.
9. Separate Codex-completed work from human-only actions.
10. Record the experiment, cost, prompt version, and analytics fields.

## Content Rules

- Create one clear discovery per video.
- Put the conclusion, contradiction, or curiosity gap in the first three seconds.
- Use short conversational English and explain Japanese terms.
- Avoid universal claims, cultural superiority, tourism-ad language, and unsupported statistics.
- Prefer real Japanese daily-life evidence over generic or stereotypical imagery.
- Show Sakashia as a trustworthy guide, not an idol, host, or exaggerated influencer.

## Production Rules

- Target 1080x1920 and 30-60 seconds unless the platform task requires another format.
- Keep subtitles readable on phones, within two lines, and clear of the face and platform UI.
- Use the avatar selectively; introduce visual changes or proof every 2-5 seconds when useful.
- Prefer self-shot B-roll, then licensed stock, then AI-generated footage.
- Lock one approved character identity and voice before scaling.
- Review the final rendered media, not only source files or prompts.

## Tool Decisions

- Use HeyGen for avatar tests and production only after checking the selected avatar and motion engine.
- Compare HeyGen voice with ElevenLabs before adding a recurring subscription.
- Use Runway only when real or licensed B-roll cannot serve the scene.
- Keep FFmpeg or the existing editor as the reproducible final assembly layer.
- Keep public posting manual during the first 30 videos.
- Do not add a tool unless it fixes a measured quality, speed, or cost bottleneck.

## Approval Gates

Require human approval for:

- Public posting or account changes
- Identity and voice consent
- Purchases and paid API plans
- Final factual and cultural approval
- Music, footage, image, font, and trademark rights when not already documented
- Sensitive political, religious, ethnic, legal, medical, or safety content

## Output Standard

For substantive tasks, return or create:

1. Decision or deliverable
2. Evidence and assumptions
3. Files produced and their locations
4. Verification performed
5. Exact next human action

When analyzing performance, distinguish observed data from hypotheses and define the next controlled experiment.
