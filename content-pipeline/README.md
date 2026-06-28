# Sakashia Japan Content Pipeline v1.0

テーマを1つ入力すると、動画企画から公開前チェックまでの成果物を自動生成するMVPです。

外部APIなし、Python標準ライブラリのみで動きます。

## 生成される成果物

- `research/research_report.md`
- `research/ideas.md`
- `scripts/script.md`
- `reviews/english_review.md`
- `reviews/cultural_review.md`
- `publishing/youtube_caption.txt`
- `publishing/instagram_caption.txt`
- `publishing/tiktok_caption.txt`
- `publishing/hashtags.txt`

各実行結果は `runs/` にも保存されます。

## 使い方

```bash
python3 content-pipeline/pipeline.py "Why Japanese people never talk on trains"
```

別のテーマ例:

```bash
python3 content-pipeline/pipeline.py "Why Japan is so clean"
python3 content-pipeline/pipeline.py "Why Japanese convenience stores are famous"
```

## 設計方針

MVPでは、以下の6エージェントをローカルで順番に実行します。

1. Research Agent
2. Idea Generator Agent
3. Script Writer Agent
4. English Quality Agent
5. Cultural Review Agent
6. Publishing Agent

将来的にAI APIを接続する場合も、各Agent関数を差し替えるだけで拡張できます。

## 品質基準

優先順位:

1. 海外ユーザーに理解しやすい
2. 誤情報を含まない
3. 日本文化を正確に伝える
4. 炎上リスクを避ける
5. エンタメ性を維持する

## MVPの限界

- 最新トレンド調査は外部検索を使っていません
- 事実確認は一般的な日本文化知識と安全な表現ルールに基づきます
- 公開前に、固有名詞、統計、法律、事件、医療、政治に関する内容は追加確認してください
