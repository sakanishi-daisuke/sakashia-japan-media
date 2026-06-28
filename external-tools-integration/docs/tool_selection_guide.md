# Tool Selection Guide

## Priority Ranking

| Priority | Tool | Reason |
|---:|---|---|
| 1 | ElevenLabs | Voice quality has the largest impact on perceived quality. |
| 2 | HeyGen | Natural avatar speech is central to the Sakashia brand. |
| 3 | FFmpeg | Needed for repeatable final assembly and scaling. |
| 4 | Google Drive | Needed for organized review, storage, and sharing. |
| 5 | Runway | Valuable for retention, but should be used selectively because it can increase cost. |

## ElevenLabs

### Adoption Reason

Sakashia Japan needs calm, natural, easy-to-understand English narration. ElevenLabs is suitable for high-quality TTS and later multilingual expansion.

### Use For

- English voiceover
- Male calm voice
- Country-specific voice variants later

### Pros

- Natural voice quality
- Voice IDs can be managed
- API output can be directly stored as MP3/WAV
- Good fit for repeated short-form production

### Cons

- Cost increases with regeneration
- Voice consistency requires voice ID discipline
- Pronunciation must be tested for Japanese terms

### Alternatives

- OpenAI TTS
- Google Cloud TTS
- Amazon Polly
- Azure Speech

### Recommendation

Use ElevenLabs first for Mode A and Mode B. Create one primary Sakashia English voice and one backup voice.

## HeyGen

### Adoption Reason

Sakashia Japan needs a consistent official avatar speaking naturally. HeyGen can use an avatar ID and generate avatar-based videos with 9:16 output support.

### Use For

- Sakashia talking avatar
- Lip-sync video
- Photo or digital twin avatar workflows

### Pros

- Avatar-based video generation
- API supports avatar ID
- Can use audio URL or script/voice flow
- Good production fit for talking-head videos

### Cons

- Avatar creation and approval may require setup
- Identity consistency depends on approved avatar asset
- Generation cost can grow quickly
- API failures may take time to detect if async

### Alternatives

- D-ID
- Synthesia
- Runway Avatar Video
- SadTalker/Wav2Lip self-hosted

### Recommendation

Use HeyGen for the first 30 videos with manual review. Lock one official `HEYGEN_AVATAR_ID`.

## Runway

### Adoption Reason

Sakashia Japan videos can become monotonous if every video is only avatar talking. Runway can generate short B-roll clips for train, convenience store, vending machine, street, and work-life contexts.

### Use For

- Selective B-roll
- Japanese daily-life ambience
- Supporting visuals where no real footage exists

### Pros

- Useful for visual variety
- API supports video generation workflows and task management
- Good for retention-focused clips

### Cons

- Generated Japan visuals may become stereotypical
-人物の顔や商標が混じるリスクがある
- Cost can be high
- Clips need manual review

### Alternatives

- Licensed stock footage
- Self-shot smartphone B-roll
- Pexels/Pixabay with license review
- Google Photos/local footage library

### Recommendation

Use Runway only for important videos and B-roll gaps. Build a reusable real B-roll library as soon as possible.

## FFmpeg

### Adoption Reason

FFmpeg gives repeatable final assembly: scaling, audio, subtitles, overlays, trimming, and export settings.

### Use For

- 1080x1920 conversion
- Subtitle burn-in
- Audio normalization
- B-roll insertion
- Final MP4 export

### Pros

- Reliable and scriptable
- Low cost
- Repeatable
- Easy to run locally or on a server

### Cons

- Command complexity
- Needs installation
- Visual timing still needs QA

### Alternatives

- CapCut manual templates
- Premiere Pro
- DaVinci Resolve scripts
- Cloud render service

### Recommendation

Use FFmpeg for Mode B after the first manual workflow is stable. Keep CapCut/Premiere for Mode A.

## Google Drive

### Adoption Reason

The team needs a simple place to review, archive, share, and manage completed files.

### Use For

- Final video storage
- Source asset storage
- Review sharing
- Daily archive

### Pros

- Easy review by phone and PC
- Share links
- Folder-based workflow
- Works well with Google Sheets logs

### Cons

- API credentials setup
- Upload failure handling required
- Permissions can block automation

### Alternatives

- Dropbox
- Notion
- Frame.io
- YouTube unlisted uploads

### Recommendation

Use Google Drive as the production archive and connect it to the posting log.
