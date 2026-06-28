# Environment Variables Example

Do not put real keys in this file.

Use `.env.local` or a secret manager.

```bash
# ElevenLabs
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=
ELEVENLABS_MODEL_ID=eleven_multilingual_v2
ELEVENLABS_OUTPUT_FORMAT=mp3_44100_128

# HeyGen
HEYGEN_API_KEY=
HEYGEN_AVATAR_ID=
HEYGEN_VOICE_ID=
HEYGEN_CALLBACK_URL=

# Runway
RUNWAY_API_KEY=
RUNWAY_MODEL=
RUNWAY_DEFAULT_DURATION=4

# FFmpeg
FFMPEG_PATH=ffmpeg
FFMPEG_PRESET=medium
FFMPEG_CRF=18
FFMPEG_AUDIO_BITRATE=192k

# Google Drive
GOOGLE_DRIVE_FOLDER_ID=
GOOGLE_DRIVE_REVIEW_FOLDER_ID=
GOOGLE_DRIVE_FINAL_FOLDER_ID=
GOOGLE_DRIVE_SOURCE_ASSETS_FOLDER_ID=
GOOGLE_DRIVE_REPORTS_FOLDER_ID=
GOOGLE_DRIVE_SHARED_DRIVE_ID=
GOOGLE_APPLICATION_CREDENTIALS=

# Production settings
SAKASHIA_PRODUCTION_MODE=manual_review
SAKASHIA_MAX_REGENERATIONS=1
SAKASHIA_MAX_RUNWAY_CLIPS_PER_VIDEO=2
SAKASHIA_DEFAULT_RESOLUTION=1080x1920
SAKASHIA_DEFAULT_DURATION_MAX=60
```

## Local File Mapping

Keep IDs in a private JSON file:

```json
{
  "elevenlabs": {
    "primary_voice_id": "replace_me",
    "backup_voice_id": "replace_me"
  },
  "heygen": {
    "primary_avatar_id": "replace_me",
    "anime_avatar_id": "replace_me"
  },
  "drive": {
    "root_folder_id": "replace_me",
    "review_folder_id": "replace_me",
    "final_folder_id": "replace_me"
  }
}
```
