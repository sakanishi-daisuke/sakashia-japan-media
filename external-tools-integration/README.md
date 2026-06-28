# Sakashia Japan External Tools Integration Plan v1.0

Sakashia Japanの動画制作で、音声、口パク、B-roll、字幕、最終合成、保存共有を外部ツールと連携するための設計書です。

## Documents

- `docs/integration_architecture.md`
- `docs/tool_selection_guide.md`
- `docs/api_connection_spec.md`
- `docs/env_example.md`
- `docs/production_flow.md`
- `docs/error_handling_plan.md`
- `docs/cost_control_plan.md`

## Position

This system connects downstream of:

- `content-pipeline`
- `character-system`
- `talking-avatar-pipeline`
- `thumbnail-system`

## Recommended First Implementation

Start with Mode A: High Quality Manual Review for the first 30 videos.

Use:

1. Content Pipeline for script
2. ElevenLabs for voice
3. HeyGen for Sakashia talking avatar
4. Runway only for selected B-roll scenes
5. FFmpeg or CapCut/Premiere for final assembly
6. Google Drive for storage and review

Do not start with full automation. The first priority is stable quality and character consistency.
