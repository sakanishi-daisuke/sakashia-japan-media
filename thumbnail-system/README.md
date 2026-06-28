# Sakashia Japan Thumbnail System v1.0

動画テーマを1つ入力すると、サムネイル文言、レイアウト、画像生成プロンプト、SNS別カバー仕様、品質チェック、MVPのPNGカバーを生成します。

## 使い方

CodexバンドルPythonにはPillowが入っているため、PNG生成まで行う場合は以下を使います。

```bash
/Users/sakanishidaisuke/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 thumbnail-system/pipeline.py "Why Japanese people never talk on trains"
```

通常の `python3` でもコピーやプロンプトは生成できますが、環境によってPNG生成にはPillowが必要です。

## 出力

- `copy/thumbnail_copy.txt`
- `layouts/thumbnail_layout.md`
- `prompts/thumbnail_prompt.md`
- `outputs/thumbnail_design_spec.md`
- `reports/thumbnail_quality_check.md`
- `outputs/output_thumbnail.png`
- `platform_versions/youtube_shorts_cover.png`
- `platform_versions/instagram_reels_cover.png`
- `platform_versions/tiktok_cover.png`

## 基本方針

- 英語テキストは3から6語
- Sakashiaの顔を大きく見せる
- 日本感は入れるが観光広告に寄せない
- ネオンや安っぽい釣りサムネを避ける
- Character Bibleの一貫性を優先する

## 連携

- Content Pipeline: topic and script
- Character System: approved Sakashia character asset
- Talking Avatar Pipeline: video topic and scene plan
