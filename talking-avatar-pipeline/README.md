# Sakashia Japan Talking Avatar Pipeline v1.0

英語台本から、Sakashia Japan公式キャラクターの縦型ショート動画一式を生成するMVPです。

このMVPは、外部AI動画APIなしで動作します。

- 音声生成: macOS `say`
- WAV変換: macOS `afconvert`
- MP4組み立て: Swift + AVFoundation
- 台本解析、字幕、シーン計画、QA: Python標準ライブラリ

## 生成物

- `output/final_video.mp4`
- `voice/voiceover.wav`
- `subtitles/subtitles.srt`
- `subtitles/subtitles_ass.ass`
- `subtitles/subtitles_burned_video.mp4`
- `subtitles/subtitles_preview.mp4`
- `output/avatar_talking_video.mp4`
- `scenes/scene_plan.md`
- `output/asset_manifest.json`
- `reports/production_report.md`

## 使い方

```bash
python3 talking-avatar-pipeline/pipeline.py talking-avatar-pipeline/input/sample_script.md
```

Content Pipelineの最新台本を使う場合:

```bash
python3 talking-avatar-pipeline/pipeline.py content-pipeline/scripts/script.md
```

アニメ風アバターを使う場合:

```bash
python3 talking-avatar-pipeline/pipeline.py content-pipeline/scripts/script.md --avatar-mode anime
```

実写写真ベースを使う場合:

```bash
python3 talking-avatar-pipeline/pipeline.py content-pipeline/scripts/script.md --avatar-mode realistic
```

補助映像プラン重視モード:

```bash
python3 talking-avatar-pipeline/pipeline.py content-pipeline/scripts/script.md --mode scene-support
```

## 運用モード

### Mode A: Simple Talking Avatar

- アバターが話す
- 英語字幕を焼き込む
- 背景はシンプル
- 量産向け

### Mode B: Talking Avatar + Scene Support

- アバターが話す
- 字幕を焼き込む
- B-roll挿入指示を詳細化
- 重要動画向け

MVPではMP4内へのB-roll自動挿入は行わず、`scene_plan.md` に挿入指示を出します。

## 現時点の制約

このMVPの口パクは、外部のリップシンクAIを使わない静止アバター動画です。
`Lip Sync Video Module` は差し替え可能な構造にしてあり、今後 HeyGen、D-ID、Runway、SadTalker 等へ接続できます。

品質上、公開前に `reports/production_report.md` と実際の動画を人間が確認してください。
