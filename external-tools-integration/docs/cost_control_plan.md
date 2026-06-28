# Cost Control Plan

## Cost Control Goal

Keep quality high without letting external API costs grow unpredictably.

## Cost Log

Every production run must write:

`cost_log.json`

Example:

```json
{
  "video_id": "SJ_001",
  "date": "2026-06-19",
  "mode": "manual_review",
  "elevenlabs": {
    "characters": 520,
    "requests": 1,
    "regenerations": 0,
    "estimated_cost": null
  },
  "heygen": {
    "jobs": 1,
    "regenerations": 0,
    "duration_sec": 43,
    "estimated_cost": null
  },
  "runway": {
    "clips": 1,
    "regenerations": 0,
    "duration_sec": 4,
    "estimated_cost": null
  },
  "total_estimated_cost": null,
  "approved_by": ""
}
```

## Monthly Tracking

Track:

- number of videos generated
- ElevenLabs characters used
- HeyGen minutes used
- Runway clips used
- failed generations
- regeneration count
- average cost per completed video

## Regeneration Limits

Default:

- Voice regeneration: max 1
- HeyGen regeneration: max 1
- Runway regeneration: max 1 per selected clip
- Full final video regeneration: max 1

More than this requires manual approval.

## Mode A: High Quality Manual Review

Use for:

- first 30 videos
- brand-defining videos
- videos expected to become evergreen

Cost policy:

- Allow Runway B-roll
- Allow one voice regeneration
- Allow one HeyGen regeneration
- Manual approval before every additional paid generation

## Mode B: Semi-Automated Daily Production

Use for:

- daily posting
- proven topic formats
- low-risk videos

Cost policy:

- Default avatar-only
- Use no Runway unless scene-support mode is selected
- No more than one paid video generation
- If HeyGen fails, queue for manual repair instead of regenerating repeatedly

## Runway Control

Runway can become the largest variable cost.

Rules:

- Max 2 B-roll clips per video in daily mode
- Max 4 B-roll clips in high-quality mode
- Prefer reusable B-roll library before generating new clips
- Do not generate B-roll for generic scenes already available

## Voice Control

Rules:

- Lock primary voice ID
- Keep pronunciation dictionary for Japanese terms
- Review text before generating audio
- Avoid regenerating just for small tone preference

## HeyGen Control

Rules:

- Lock official avatar ID
- Use approved voiceover
- Do not test many avatar variants in production jobs
- Keep failed job IDs for support and audit

## Cost Dashboard Fields

Recommended Google Sheet columns:

- Video ID
- Date
- Topic
- Mode
- ElevenLabs requests
- ElevenLabs characters
- HeyGen jobs
- HeyGen duration
- Runway clips
- Runway seconds
- Regenerations
- Estimated cost
- Final status
- Notes

## Decision Rule

If a video is not strategically important, do not spend premium B-roll or multiple regeneration attempts on it.

Use the cheapest reliable workflow until data proves the topic deserves higher production investment.
