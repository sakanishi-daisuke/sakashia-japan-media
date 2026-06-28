# Sakashia Japan Character System v1.0

Sakashia Japan公式キャラクターの一貫性を維持するためのCharacter Bible、Visual Spec、Prompt System、Avatar Pipelineです。

## 使う順番

1. `docs/character_bible.md` でキャラクターの公式設定を確認する
2. `docs/visual_spec.md` で見た目の固定要素を確認する
3. `docs/prompt_master.md` から用途別プロンプトを選ぶ
4. `docs/negative_prompt_guide.md` を必ず追加する
5. 生成後に `docs/consistency_checklist.md` で判定する
6. 承認素材は `references/approved_outputs/` に保存する

## 重要ルール

一番大事なのは一貫性です。

高品質な画像でも、本人と違う顔・若すぎる顔・派手すぎる印象・VTuber化しすぎた表現は不採用にします。

## 参照素材

- `references/source_photos/`: 本人写真
- `references/anime_references/`: アニメ風参照画像
- `references/approved_outputs/`: 今後の承認済み生成物
- `references/rejected_outputs/`: 今後の却下例

## 出力先

- `exports/profile/`
- `exports/thumbnails/`
- `exports/talking_avatar/`
- `exports/standing_avatar/`
