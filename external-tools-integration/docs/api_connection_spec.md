# API Connection Spec

## Environment Variable Policy

Never hardcode API keys in scripts.

Use:

- local `.env`
- OS keychain
- deployment secret manager
- GitHub Actions secrets if used later

Do not commit real API keys.

## ElevenLabs API

### Purpose

Generate English voiceover from final script text.

### Required Environment Variables

- `ELEVENLABS_API_KEY`
- `ELEVENLABS_VOICE_ID`
- `ELEVENLABS_MODEL_ID`
- `ELEVENLABS_OUTPUT_FORMAT`

### Official Endpoint Pattern

`POST https://api.elevenlabs.io/v1/text-to-speech/:voice_id`

### Request

Headers:

```text
xi-api-key: ${ELEVENLABS_API_KEY}
Content-Type: application/json
```

Query:

```text
output_format=mp3_44100_128
```

Body:

```json
{
  "text": "In Japan, trains can be packed, but still surprisingly quiet.",
  "model_id": "eleven_multilingual_v2",
  "voice_settings": {
    "stability": 0.55,
    "similarity_boost": 0.75,
    "style": 0.15,
    "use_speaker_boost": true
  }
}
```

### Output

- `voice/voiceover.mp3`
- `voice/voice_metadata.json`

### Retry Policy

- Retry 2 times for 429 or 5xx
- Exponential backoff: 5s, 20s
- Do not retry endlessly because voice generation costs money
- Save failed request metadata without API key

## HeyGen API

### Purpose

Generate Sakashia talking avatar video from avatar ID and audio/script.

### Required Environment Variables

- `HEYGEN_API_KEY`
- `HEYGEN_AVATAR_ID`
- `HEYGEN_VOICE_ID`
- `HEYGEN_CALLBACK_URL` optional

### Official Endpoint Pattern

`POST https://api.heygen.com/v3/videos`

### Preferred Request: Audio-Based Lip Sync

Use ElevenLabs audio as the source of truth.

```json
{
  "type": "avatar",
  "avatar_id": "${HEYGEN_AVATAR_ID}",
  "title": "SJ_001_train_silence",
  "resolution": "1080p",
  "aspect_ratio": "9:16",
  "fit": "cover",
  "background": {
    "value": "#F4EFE7"
  },
  "caption": {
    "file_format": "srt",
    "style": "default"
  },
  "output_format": "mp4",
  "audio_url": "https://public-or-signed-url/voiceover.mp3",
  "callback_url": "${HEYGEN_CALLBACK_URL}",
  "callback_id": "SJ_001_train_silence"
}
```

### Alternative Request: Script-Based

Use only if HeyGen voice is approved:

```json
{
  "type": "avatar",
  "avatar_id": "${HEYGEN_AVATAR_ID}",
  "voice_id": "${HEYGEN_VOICE_ID}",
  "script": "In Japan, trains can be packed, but still surprisingly quiet.",
  "aspect_ratio": "9:16",
  "resolution": "1080p",
  "output_format": "mp4"
}
```

### Output

- `avatar/avatar_talking_video.mp4`
- `avatar/heygen_job.json`
- `avatar/heygen_result.json`

### Retry Policy

- Use idempotency or callback ID if available
- Retry only if the request clearly failed before job creation
- If a job was created, poll job status instead of creating a duplicate
- Limit to 1 paid regeneration per video without manual approval

## Runway API

### Purpose

Generate short B-roll clips for specific scene plan segments.

### Required Environment Variables

- `RUNWAY_API_KEY`
- `RUNWAY_MODEL`
- `RUNWAY_DEFAULT_DURATION`

### API Areas

Runway's official API reference includes:

- text-to-video
- image-to-video
- video-to-video
- uploads
- task management

### B-roll Prompt Input

Create from `scene_plan.md`.

Example:

```json
{
  "scene_id": "scene_02",
  "duration_sec": 4,
  "prompt": "Realistic Japanese train platform in the morning, quiet passengers waiting in line, no visible brand logos, no close-up identifiable faces, calm documentary style, vertical 9:16."
}
```

### Safety Rules

- Avoid readable brand logos
- Avoid close-up identifiable faces
- Avoid stereotypes such as samurai, ninja, geisha unless topic specifically requires careful explanation
- Avoid political, religious, or ethnic content
- Prefer documentary daily-life realism

### Output

- `broll/broll_scene_02.mp4`
- `broll/runway_task_scene_02.json`

### Retry Policy

- Retry technical failure once
- Do not regenerate for style preference more than once without approval
- If B-roll is not critical, skip it and use avatar-only edit

## FFmpeg Integration

### Purpose

Final assembly.

### Inputs

- `avatar_talking_video.mp4`
- `voiceover.mp3`
- `subtitles.srt`
- `broll/*.mp4`
- `thumbnail/output_thumbnail.png` optional

### Basic Command

```bash
ffmpeg -y \
  -i avatar_talking_video.mp4 \
  -i voiceover.mp3 \
  -vf "scale=1080:1920,subtitles=subtitles.srt" \
  -c:v libx264 -preset medium -crf 18 \
  -c:a aac -b:a 192k \
  -shortest final_video.mp4
```

### Audio Normalization

```bash
ffmpeg -y -i input.mp4 \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" \
  -c:v copy output_normalized.mp4
```

### Output

- `final_video.mp4`
- `subtitles_burned_video.mp4`
- `assembly_log.txt`

## Google Drive Integration

### Purpose

Store and share completed production files.

### Required Environment Variables

- `GOOGLE_DRIVE_FOLDER_ID`
- `GOOGLE_APPLICATION_CREDENTIALS` if using service account
- `GOOGLE_DRIVE_SHARED_DRIVE_ID` optional

### Upload Method

Use resumable upload for video files.

Recommended Drive structure:

```text
Sakashia Japan/
  01_Final Videos/
  02_Review/
  03_Source Assets/
  04_B-roll/
  05_Reports/
  99_Archive/
```

### Output

- Drive file ID
- share URL
- upload log

### Retry Policy

- Resume interrupted uploads
- Retry 5xx
- Do not duplicate files if upload partially succeeded
