# Integration Architecture

## Purpose

This architecture connects external tools to the Sakashia Japan production system so the team can improve voice quality, lip-sync quality, B-roll quality, subtitle reliability, final video assembly, and file management without losing brand consistency.

## System Overview

```mermaid
flowchart TD
  A["Content Pipeline: script.md"] --> B["Script QA"]
  B --> C["ElevenLabs: voiceover.mp3"]
  B --> D["Scene Planner: B-roll plan"]
  C --> E["HeyGen: avatar_talking_video.mp4"]
  D --> F["Runway: B-roll clips"]
  E --> G["FFmpeg Assembly"]
  F --> G
  B --> H["Subtitle Generator: subtitles.srt"]
  H --> G
  G --> I["final_video.mp4"]
  I --> J["QA Review"]
  J --> K["Google Drive Archive"]
  K --> L["Manual Posting"]
```

## Tool Roles

| Tool | Main Role | Output |
|---|---|---|
| ElevenLabs | Natural English male voiceover | `voiceover.mp3` or `voiceover.wav` |
| HeyGen | Sakashia talking avatar video | `avatar_talking_video.mp4` |
| Runway | B-roll for Japanese daily-life scenes | `broll_scene_*.mp4` |
| FFmpeg | Final video assembly, subtitles, audio, scaling | `final_video.mp4` |
| Google Drive | Storage, review, archive, sharing | cloud folder and share links |

## Data Flow

1. `content-pipeline/scripts/script.md` is the source of truth for narration.
2. Script is normalized into `script_parsed.json`.
3. ElevenLabs generates voiceover from final narration text.
4. HeyGen uses `avatar_id` plus either script/voice or uploaded audio to generate a lip-sync avatar video.
5. Scene Planner generates B-roll prompts and time ranges.
6. Runway generates only the B-roll clips that improve retention or clarity.
7. Subtitle module creates `subtitles.srt`.
8. FFmpeg combines avatar video, B-roll, audio, and subtitles into 1080x1920 MP4.
9. QA module validates duration, resolution, audio, subtitles, identity consistency, and brand fit.
10. Google Drive stores final video, source assets, and production report.

## Automation vs Manual Review

### Automate First

- Script parsing
- Voice generation request
- Avatar video generation request
- Subtitle file creation
- B-roll prompt generation
- FFmpeg assembly
- Production report generation
- Google Drive upload

### Manual Review Required

- Final script factual review
- Voice tone approval for first 30 videos
- Sakashia identity consistency
- Lip-sync naturalness
- B-roll cultural safety
- Subtitle readability on phone
- Final publish approval

## Recommended Integration Folder

```text
/production-runs
  /YYYY-MM-DD
    /SJ_001_train_silence
      script.md
      script_parsed.json
      voiceover.mp3
      avatar_talking_video.mp4
      broll/
      subtitles.srt
      final_video.mp4
      production_report.md
      cost_log.json
```

## Key Design Principle

Use external tools for quality, but keep control files local.

The local system should always know:

- what prompt was used
- what API request was sent
- what file came back
- how much it cost
- whether a human approved it
- whether it is safe to publish

## Sources Checked

- ElevenLabs official API docs: text-to-speech endpoint accepts `voice_id` and returns audio.
- HeyGen official API docs: video creation supports `avatar_id`, `aspect_ratio: 9:16`, `audio_url`, `voice_id`, captions, and MP4 output.
- Runway official API reference lists text-to-video, image-to-video, video-to-video, uploads, and task management.
- Google Drive official docs recommend resumable upload for large or variable files.
- FFmpeg official docs define input `-i`, output overwrite `-y`, and core command behavior.
