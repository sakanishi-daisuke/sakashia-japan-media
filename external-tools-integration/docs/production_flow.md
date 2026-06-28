# Production Flow

## Mode A: High Quality Manual Review

Purpose:

First 30 videos.

Goal:

Reduce failure risk, establish the Sakashia quality standard, and build reusable assets.

### Steps

1. Generate script with `content-pipeline`.
2. Human reviews script for factual safety and cultural risk.
3. Generate voiceover with ElevenLabs.
4. Listen to voiceover.
5. If voice is approved, send voiceover to HeyGen with official Sakashia `avatar_id`.
6. Generate avatar talking video.
7. Human reviews lip-sync and identity consistency.
8. Generate B-roll plan from `scene_plan.md`.
9. Use Runway for only 0 to 2 B-roll clips.
10. Assemble in CapCut, Premiere, or FFmpeg.
11. Burn subtitles.
12. Export `final_video.mp4` in 1080x1920.
13. Run QA checklist.
14. Upload to Google Drive review folder.
15. After approval, move to final archive folder.

### Manual Review Points

- Script accuracy
- Voice tone
- Avatar identity
- Lip-sync
- Subtitle readability
- B-roll realism
- Final video pacing

## Mode B: Semi-Automated Daily Production

Purpose:

Daily posting after the first quality standard is established.

### Steps

1. Read `script.md`.
2. Generate `voiceover.mp3` with ElevenLabs.
3. Generate `subtitles.srt`.
4. Generate `avatar_talking_video.mp4` with HeyGen.
5. Generate B-roll prompts from scene plan.
6. If mode is avatar-only, skip Runway.
7. If mode is scene-support, request selected Runway B-roll.
8. Assemble with FFmpeg.
9. Generate `production_report.md`.
10. Upload final and source files to Google Drive.
11. Human checks final video before posting.

## File Naming

Format:

`SJ_{id}_{short_topic}_{YYYY-MM-DD}`

Example:

```text
SJ_001_train_silence_2026-06-19/
  script.md
  voiceover.mp3
  avatar_talking_video.mp4
  broll_scene_01.mp4
  subtitles.srt
  final_video.mp4
  production_report.md
  cost_log.json
```

## Acceptance Criteria

Before publishing:

- Duration is 30 to 60 seconds
- Resolution is 1080x1920
- Voice sounds natural
- Lip-sync is not distracting
- Subtitles are readable on phone
- Sakashia still looks like Sakashia
- B-roll does not contain risky logos, faces, or stereotypes
- Topic matches thumbnail and caption

## Recommended First 30 Videos Rule

For the first 30 videos:

- Do not fully automate posting
- Do not allow unlimited regeneration
- Save every prompt and output
- Keep a manual approval log
- Reuse the same voice and avatar IDs
