# Tool and Plugin Stack v1.0

## 1. 導入原則

- ツール数を増やすことを自動化と考えない
- 同じ機能の有料ツールを重複契約しない
- 品質差、時間短縮、売上貢献のいずれかが確認できた場合だけ固定採用する
- APIキー、アバターID、Voice IDは `.env` で管理し、チャットやGitへ貼らない
- 料金、API仕様、投稿規約は変更されるため導入時に公式情報を再確認する

## 2. 最小構成（最初の30本）

| 工程 | 採用候補 | 決定 |
|---|---|---|
| リサーチ | Web検索 + 公式一次情報 | 必須 |
| 台本・英語 | Content Pipeline + LLMレビュー | 必須 |
| アバター | HeyGen Photo Avatar / Avatar IV | テスト採用 |
| 音声 | HeyGen内蔵音声 | 先に評価 |
| 高品質音声 | ElevenLabs | 音声差が出た場合のみ |
| B-roll | 自分で撮影したスマホ映像 | 最優先 |
| 不足B-roll | ライセンス確認済みストック | 次点 |
| AI B-roll | Runway | 重要動画のみ |
| 編集 | CapCutまたはPremiere + FFmpeg | 必須 |
| 字幕 | 編集ソフト + SRT | 必須 |
| 保管 | Google Drive | 必須 |
| KPI | Google Sheets / CSV | 必須 |
| 投稿 | 各SNSで手動確認後に投稿 | 初期標準 |

## 3. Codexプラグイン

### P0: 今すぐ使う

| プラグイン | 用途 | 運用ルール |
|---|---|---|
| Browser / Chrome | ローカル画面、SNS、HeyGenの確認 | ログイン状態が必要な操作はChromeを使用。公開は人間が最終確認 |
| Google Drive | 素材、完成動画、台本、レビュー共有 | 1動画1フォルダ。公開版を明確に分ける |
| Spreadsheets | 投稿ログ、KPI、コスト分析 | 週次で上位・下位動画を比較 |
| HeyGen | Photo Avatar、Digital Twin、動画生成 | 公式アバターを1つに固定し、テスト生成を記録 |
| Canva | カバー、SNS別リサイズ | テンプレートを固定して文字量を制限 |

### P1: 30本までに追加

| プラグイン | 用途 | 導入条件 |
|---|---|---|
| Gmail | スポンサー、問い合わせ、運用通知 | 問い合わせ導線を公開した時点 |
| GitHub | パイプライン、プロンプト、設定の履歴管理 | API連携コードを運用開始する前 |
| Documents | SOP、スポンサー資料、契約前資料 | 外部メンバーや取引先が増えた時点 |

### P2: 必要時のみ

| プラグイン | 用途 | 判断 |
|---|---|---|
| Figma | ブランドシステム、Web UI | Canvaで不足した場合 |
| Presentations | スポンサー営業資料 | 月間実績が説明できる段階 |
| PDF | メディアキット、商品 | 収益化開始時 |

## 4. 外部サービス

### 制作

| ツール | 役割 | 優先度 | 注意 |
|---|---|---:|---|
| HeyGen | 口パク、Photo Avatar、Digital Twin | P0 | Photo AvatarとDigital Twinを混同しない |
| ElevenLabs | 自然な英語音声、Voice ID固定 | P1 | HeyGen音声との比較後に契約判断 |
| FFmpeg | 合成、字幕、音量、解像度、書き出し | P0 | 再現可能なコマンドを保存 |
| CapCut / Premiere | 最終目視編集 | P0 | 最初の30本は手動QAを残す |
| Runway | 不足B-roll生成 | P2 | 商標、架空の日本、人物崩れを確認 |

### 配信・分析

| ツール/API | 役割 | 導入時期 |
|---|---|---|
| YouTube Studio / Analytics API | Shorts分析 | 投稿開始時 / APIは30本後 |
| TikTok Analytics | 視聴維持、地域、反応 | 投稿開始時 |
| Instagram Insights / Meta Graph API | Reels分析 | 投稿開始時 / APIは30本後 |
| Google Sheets | 全プラットフォーム統合ログ | 投稿開始時 |
| GA4 + Search Console | Web流入と検索 | Web公開時 |

投稿管理サービスは、各SNSの予約投稿が負担になった段階でBuffer、Metricool等を比較する。初期から導入すると、投稿失敗や機能差の原因切り分けが難しくなる。

### 所有メディア・収益化

| 領域 | 候補 | 導入条件 |
|---|---|---|
| Web | WordPress、Webflow、Next.js | 勝ちカテゴリが決まった後 |
| メール | Kit、Beehiiv等 | 無料配布物が用意できた後 |
| コミュニティ | Discord等 | 継続参加を望む視聴者が確認できた後 |
| 決済 | Stripe等 | 商品と返金ルールが決まった後 |

## 5. 作成すべきCodexカスタムスキル

| Skill名 | 役割 | 優先度 |
|---|---|---:|
| `sakashia-research` | 最新トレンド、競合、一次情報、テーマ候補 | P0 |
| `sakashia-script` | 30〜60秒英語台本とフック | P0 |
| `sakashia-fact-cultural-review` | 誤情報、文化、炎上、権利確認 | P0 |
| `sakashia-production` | 音声、HeyGen、字幕、B-roll、QA | P0 |
| `sakashia-thumbnail` | 3〜6語のコピーとカバー生成 | P1 |
| `sakashia-localization` | 国別フック、字幕、CTA調整 | P1 |
| `sakashia-analytics` | 週次分析、仮説、次の実験 | P1 |
| `sakashia-publishing` | 投稿パッケージと公開前確認 | P1 |

カスタムスキルは最初から8個実装せず、既存パイプラインを使って10本制作した後、繰り返し作業が多い順に作成する。

## 6. 1動画の標準フォルダ

```text
production-runs/YYYY-MM-DD/SJ_###_slug/
  source.json
  research.md
  sources.json
  script_en.md
  localization/
  voice/
  avatar/
  broll/
  subtitles/
  thumbnail/
  final/
  publishing/
  qa_report.md
  cost_log.json
  analytics.json
```

## 7. API連携の導入順

1. Google Drive保存
2. ElevenLabs音声生成
3. HeyGen動画生成
4. FFmpeg自動合成
5. YouTube Analytics取得
6. Meta/TikTok分析取得
7. 投稿API

投稿APIは最後にする。誤投稿、規約、権限、予約失敗のリスクが高く、初期のボトルネックは投稿操作ではなくコンテンツ品質だからです。

