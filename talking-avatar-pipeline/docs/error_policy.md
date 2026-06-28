# Error Policy

## Voice Generation Failure

Detection:

- `say` returns non-zero
- WAV is missing
- WAV duration is zero

Retry:

1. Retry with fallback voice `Alex`
2. Convert again with `afconvert`
3. If still zero-duration, generate silent placeholder WAV

Log:

- `logs/pipeline.log`
- `voice/voice_metadata.json`
- `reports/production_report.md`

Manual action:

- Replace `voice/voiceover.wav` with production TTS before publishing

## Lip Sync Video Failure

Detection:

- Local render command returns non-zero
- Output MP4 is missing
- Encoder unavailable

Retry:

1. Attempt local Swift render
2. Write `output/external_render_job.json`
3. Use external renderer or ffmpeg later

Manual action:

- Send avatar image and voiceover to HeyGen, D-ID, Runway, SadTalker, Wav2Lip, or CapCut

## Subtitle Timing Drift

Detection:

- Voice duration differs from estimate
- Captions appear too early or late

Retry:

1. Rebuild cues from actual voice duration
2. Shorten long captions
3. Manually adjust SRT if needed

## Avatar Loading Failure

Detection:

- Selected avatar file missing
- Character System path missing

Retry:

1. Restore official avatar asset
2. Re-run Avatar Selection Module

Manual action:

- Do not use random substitute images
- Return to Character Bible and approved assets

## Resolution Mismatch

Detection:

- Output is not 1080x1920

Retry:

1. Re-render with default settings
2. Reject if platform-safe area is broken

## Duration Over 60 Seconds

Detection:

- Voice duration exceeds `max_duration_sec`

Retry:

1. Shorten script
2. Split into two videos
3. Slightly increase speaking speed only if clarity remains high

## Text Too Long

Detection:

- Subtitle exceeds two lines
- Caption is difficult to read on phone

Retry:

1. Split sentence
2. Remove non-essential words
3. Move detail into B-roll or next video

## Identity Drift

Detection:

- Avatar no longer looks like Sakashia
- Hair, age, face, or tone changes significantly

Retry:

1. Reject output
2. Return to `character-system/docs/character_bible.md`
3. Use approved avatar only

Manual action:

- Identity consistency beats visual quality
