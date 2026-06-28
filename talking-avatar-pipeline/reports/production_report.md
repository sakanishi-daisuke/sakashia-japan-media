# Production Report

Created At: 2026-06-19T19:39:25
Title: Why Japanese people never talk on trains
Mode: simple
Duration: 34.00 sec
Resolution: 1080x1920

## Output Files

- Final video: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/output/final_video.mp4`
- Voiceover: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/voice/voiceover.wav`
- SRT subtitles: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/subtitles/subtitles.srt`
- ASS subtitles: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/subtitles/subtitles_ass.ass`
- Burned subtitle video: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/subtitles/subtitles_burned_video.mp4`
- Avatar talking video: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/output/avatar_talking_video.mp4`
- Scene plan: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/scenes/scene_plan.md`
- Asset manifest: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/output/asset_manifest.json`

## QA Checklist

- Voice generated: PLACEHOLDER
- Subtitle file generated: PASS
- Vertical MP4 generated: NEEDS EXTERNAL RENDERER
- 1080x1920 target: PENDING
- Avatar selected from Character System: PASS
- Brand consistency requires manual visual review: CHECK MANUALLY
- Lip-sync naturalness: MVP LIMITATION
- Subtitle timing: CHECK MANUALLY

## Warnings

- Lip-sync is MVP static-avatar rendering. Use a dedicated lip-sync provider for production-grade mouth movement.

## Render Status

MP4 rendering did not complete in the current environment.
External render job: `/Users/sakanishidaisuke/Documents/海外向けチャンネルチーム/talking-avatar-pipeline/output/external_render_job.json`

The pipeline still generated the script parse, voice placeholder, subtitle files, avatar selection, scene plan, manifest, and QA report.

## Error Policy

- Voice generation failure: retry with fallback macOS voice, then stop with log.
- Lip-sync/video render failure: stop and inspect `logs/pipeline.log`.
- Subtitle timing drift: regenerate cues from actual voice duration.
- Avatar load failure: stop and restore missing Character System asset.
- Resolution mismatch: reject output and rerender.
- Duration over 60 seconds: shorten script or increase speaking speed only after review.
- Text too long: split script into shorter cue segments.
- Identity drift: reject avatar source and return to Character Bible.
