# Module Contracts

## Module 1: Script Parser

Input:

- Markdown or text script
- Sections: title, hook, body, closing, CTA

Output:

- `scripts/script_parsed.json`

Responsibilities:

- Extract title and narration sections
- Split long sentences
- Create narration-friendly segments
- Estimate duration before voice generation

Failure policy:

- Stop if no narration text is found
- Log source file path and parsing status

## Module 2: Voice Generation Module

Input:

- `script_parsed.json`
- `config/default_settings.json`

Output:

- `voice/voiceover.wav`
- `voice/voice_metadata.json`

MVP implementation:

- macOS `say`
- `afconvert` to WAV
- Silent WAV fallback when local voice synthesis returns zero-duration audio

Production replacement:

- ElevenLabs
- OpenAI TTS
- Google Cloud TTS
- Amazon Polly

Failure policy:

- Retry with fallback macOS voice
- If audio is zero-duration, generate placeholder WAV and mark status as `placeholder_silence`
- Production must replace placeholder before publishing

## Module 3: Avatar Selection Module

Input:

- `character-system/docs/character_bible.md`
- `character-system/docs/consistency_checklist.md`
- Avatar mode: anime or realistic

Output:

- `avatar/selected_avatar.json`
- `avatar/selected_avatar.png` or `.jpeg`

Responsibilities:

- Select official Sakashia asset
- Preserve identity and brand consistency
- Support anime and realistic modes

Failure policy:

- Stop if source avatar is missing
- Reject non-official assets unless manually approved

## Module 4: Lip Sync Video Module

Input:

- selected avatar
- voiceover
- subtitle cues

Output:

- `output/avatar_talking_video.mp4`

MVP implementation:

- Static avatar render attempt with Swift/AVFoundation
- If local encoder is unavailable, output `output/external_render_job.json`

Production replacement:

- HeyGen
- D-ID
- Runway
- SadTalker
- Wav2Lip

Failure policy:

- Do not silently fake lip-sync
- Mark output as `needs_external_renderer`
- Keep all inputs ready for external tool processing

## Module 5: Subtitle Module

Input:

- parsed script
- actual or estimated voice duration

Output:

- `subtitles/subtitles.srt`
- `subtitles/subtitles_ass.ass`
- `subtitles/subtitle_cues.json`

Responsibilities:

- Keep captions short
- Use max two lines
- Time cues proportionally to narration
- Leave face-safe lower-third layout

Failure policy:

- Regenerate cues from actual voice duration when available
- Flag manual timing review in production report

## Module 6: Scene Planner Module

Input:

- parsed script
- subtitle cues
- operation mode

Output:

- `scenes/scene_plan.md`

Responsibilities:

- Plan hook, explanation, support visual, summary, and CTA
- Suggest B-roll insertion points
- Avoid tourist-stereotype visuals

Failure policy:

- If B-roll automation is unavailable, produce manual edit instructions

## Module 7: Video Assembly Module

Input:

- avatar video
- voiceover
- subtitles
- scene plan

Output:

- `output/final_video.mp4`
- `subtitles/subtitles_burned_video.mp4`
- `subtitles/subtitles_preview.mp4`

MVP status:

- Local MP4 render is attempted
- In this environment, AVFoundation encoding may fail
- External render job is generated as fallback

Production replacement:

- ffmpeg
- CapCut template workflow
- Premiere automation
- Cloud render worker

## Module 8: QA Review Module

Input:

- manifest
- generated outputs
- render status

Output:

- `reports/production_report.md`

Responsibilities:

- Check duration
- Check voice status
- Check render status
- Check avatar source
- Flag manual review items
- Record next action when blocked
