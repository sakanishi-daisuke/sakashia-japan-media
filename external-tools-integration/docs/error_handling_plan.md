# Error Handling Plan

## API Key Missing

Detection:

- Environment variable is empty
- API returns 401 or 403

Action:

- Stop before paid generation
- Write `production_report.md`
- Tell operator which variable is missing

Retry:

- No automatic retry

## API Limit or Rate Limit

Detection:

- 429
- plan quota response
- credit exhaustion response

Action:

- Pause job
- Mark status as `blocked_rate_limit`
- Do not create duplicate paid requests

Retry:

- Exponential backoff for technical 429
- Manual approval if quota or payment issue

## Voice Generation Failure

Detection:

- No audio file
- Zero duration
- API error
- Wrong format

Action:

- Retry once
- Fall back to backup voice ID
- If still failed, stop before HeyGen

Log:

- prompt text hash
- voice ID
- model ID
- request ID
- error code

## Video Generation Failure

Detection:

- HeyGen job failed
- no video URL
- video is wrong aspect ratio
- lip-sync visibly broken

Action:

- If technical failure, retry once with same idempotency key or job recovery path
- If quality failure, require manual approval before regeneration

Do not:

- Create repeated paid jobs without approval

## Runway B-roll Failure

Detection:

- task failed
- output unsafe
- output too stylized
- visible logos or identifiable people

Action:

- Retry once with safer prompt
- If still bad, skip B-roll and use avatar-only edit

## File Format Mismatch

Detection:

- audio is not MP3/WAV
- video is not MP4/WebM
- subtitle encoding issue

Action:

- Convert with FFmpeg
- Validate duration after conversion

## Duration Over 60 Seconds

Detection:

- voiceover duration > 60 seconds
- final video duration > 60 seconds

Action:

- Shorten script
- Split into part 1 and part 2
- Do not simply speed up too much because clarity is priority

## Subtitle Drift

Detection:

- SRT timing does not match voice
- captions change too quickly

Action:

- Regenerate subtitles from actual voice duration
- Use forced alignment later if needed
- Manual check for first 30 videos

## Google Drive Upload Failure

Detection:

- upload fails
- network interruption
- permission denied

Action:

- Use resumable upload
- Retry 5xx
- If permission denied, stop and ask owner to fix folder access

## Identity Drift

Detection:

- avatar output no longer resembles Sakashia
- hairstyle, age, face, or clothing has changed

Action:

- Reject output
- Return to Character Bible
- Use approved HeyGen avatar only

## Error Log Format

```json
{
  "video_id": "SJ_001",
  "stage": "heygen_generation",
  "status": "failed",
  "error_code": "rate_limit",
  "retry_count": 1,
  "cost_incurred": true,
  "next_action": "manual_review"
}
```
