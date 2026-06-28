# Production Workflow

## Simple Talking Avatar

Use for:

- Daily posting
- MVP testing
- Fast volume production

Steps:

1. Generate script with Content Pipeline
2. Run Talking Avatar Pipeline
3. Replace placeholder voice if needed
4. Render video through local encoder or external renderer
5. Check production report
6. Publish manually

Command:

```bash
python3 talking-avatar-pipeline/pipeline.py content-pipeline/scripts/script.md --mode simple --avatar-mode anime
```

## Talking Avatar + Scene Support

Use for:

- Important videos
- Higher retention videos
- Topics needing visual explanation

Steps:

1. Generate script
2. Run scene-support mode
3. Review `scenes/scene_plan.md`
4. Prepare B-roll
5. Assemble in external editor or future automation module
6. Check final video manually

Command:

```bash
python3 talking-avatar-pipeline/pipeline.py content-pipeline/scripts/script.md --mode scene-support --avatar-mode anime
```

## External Render Job

When local MP4 render fails, use:

- `output/external_render_job.json`
- `avatar/selected_avatar.png`
- `voice/voiceover.wav`
- `subtitles/subtitles.srt`
- `scenes/scene_plan.md`

Recommended ffmpeg command after installing ffmpeg:

```bash
ffmpeg -loop 1 -i talking-avatar-pipeline/avatar/selected_avatar.png -i talking-avatar-pipeline/voice/voiceover.wav -vf "scale=1080:1920,subtitles=talking-avatar-pipeline/subtitles/subtitles.srt" -shortest talking-avatar-pipeline/output/final_video.mp4
```

For true lip-sync:

1. Upload selected avatar to lip-sync tool
2. Upload real TTS voiceover
3. Export vertical or high-resolution talking video
4. Add subtitles using SRT
5. Export final 1080x1920 MP4
