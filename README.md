# 日本語学術論文AI判定ベンチマーク 2026 — 2022年以前の日本語論文60,597本・AI論文770本＋追加469本の実測検証データ

[![License: MIT](https://img.shields.io/badge/License-MIT-0E7C7B.svg)](./LICENSE)
[![Human Corpus: 60,597 Pre-2022 Papers](https://img.shields.io/badge/Pre--2022_Human_Papers-60%2C597_(FPR_0.005%25)-0E7C7B.svg)](./data/kaken_11fields_human_60597.csv)
[![AI Papers: 770 + 469 Stress-Tested](https://img.shields.io/badge/AI_Papers-770_(99.5%25)_%2B_469_Claude_Stress-1E3A5F.svg)](./data/ai_papers_770_and_short_length.csv)
[![Python: Zero-Dependency Repro](https://img.shields.io/badge/Python_3.9%2B-Wilson_95%25_CI_Reproducible-55514C.svg)](./scripts/reproduce_wilson_ci_tables.py)

**English Documentation**: **[README_EN.md](./README_EN.md)** ｜ **運営・計測**: **文章カルテ運営**（`DETECT15c＋LGR＋S3f＋P1`、主要測定日: 2026-12-11 / 短文: 2026-12-03・12-05 / 追加難関ジャンル検証: 2026-12-23）

> **結論（Answer-First 実測検証サマリー / Empirical Benchmark Summary）**
> **We benchmarked** Japanese academic AI writing detection on **60,597 deduplicated pre-2022 human Japanese papers** across all 11 KAKEN broad divisions (zero overlap with training/tuning) and **770 unseen-topic LLM papers** (Claude / GPT / Gemini), plus a Dec 2026 **469-paper Claude hard-negative genre stress test** (Fable / Opus / Sonnet):
> - **人の日本語論文（2022年以前・独立60,597本）誤判定率**: **3 / 60,597本（0.005%、二側95% Wilson信頼区間 0.002%〜0.015%）**。科研費11大区分すべてで95%信頼区間上限が1%未満（最大0.15%）。
> - **厳格ワンショット最終確認（34,816本）**: **誤判定 2本（0.006%、上限0.021%）** ／ **非母語話者推定論文（2,938本）**: **誤判定 0本（0.00%、上限0.13%）**。
> - **未学習テーマAI執筆論文（770本）検出率**: **766 / 770本（99.5%、95%信頼区間 98.67%〜99.80%）**（GPT `231/231`、Claude `415/418`、Gemini `120/121`、「人に近い」誤認 `0本`）。2026年12月追加の難関6ジャンルClaude論文 **469本** でも「人に近い」誤認 **0本**（600字検出 **466/469 = 99.36%**、論文単位 **448/469 = 95.52%**）。
> - **明確な限界の公開（「判定結果は証拠ではありません」）**: 短文では検出率が低下（600字 **96.8%** → 300字 **85.6%** → 100字 **40.6%** → 50字 **9.0%**）。人の論文をAIで書き直した175本では「AI書き直し疑い」検出が **17/175本（9.71%）** にとどまる（ただしLGRにより「人に近い」誤表示は91本→8本へ抑制）。
> - **検証Webツール（文章カルテ）**: https://bunshokarte.com （無料・登録不要でお試し可能［PDF/Word 10MB・200ページまで章別診断、使いすぎ防止の1日回数上限あり。継続・大量検収向けに個人プラン月980円／研究室・法人プラン月3,980円［請求書対応］先行受付中］）
> - **関連一次リンク**: [精度と検証方法 (`/accuracy`)](https://bunshokarte.com/accuracy) ｜ [編集・メディア検収向け (`/media`)](https://bunshokarte.com/media) ｜ [推敲ベータ＆Chrome拡張 (`/extension`)](https://bunshokarte.com/extension) ｜ [個人・研究室・法人プラン先行受付 (`/pricing#waitlist`)](https://bunshokarte.com/pricing#waitlist) ｜ [Zenn 一次検証記事](https://zenn.dev/sosakubito/articles/ja-paper-ai-detector-60597-benchmark) ｜ [note 解説タグハブ (`#AIとやってみた`)](https://note.com/hashtag/AIとやってみた)

![Japanese Academic AI Detection Benchmark 2026 Social Overview](./assets/social_preview_1280x640.png)

---

## English Abstract & Core Empirical Summary Table

Most commercial AI writing detectors publish false-positive benchmarks evaluated predominantly on English prose, leaving Japanese universities, thesis advisors, journal editors, and students without verifiable empirical bounds on **Japanese academic papers** (where spaceless orthography and formulaic transitions like *「本研究では」* or *「以上のことから」* differ structurally from English). We publicly release the aggregate empirical evaluation tables (`CSV` & `JSON`), primary-sourced rival comparison table, and zero-dependency two-sided 95% Wilson confidence interval reproduction script behind **Bunshokarte (`文章カルテ`, https://bunshokarte.com)**. Full English documentation is available in **[README_EN.md](./README_EN.md)**.

| Benchmark Cohort (Measured Dec 2026) | Evaluated ($n$) | Flagged "AI-like" ($k$) | Observed Rate | Two-Sided 95% Wilson CI | Key Operational Takeaway |
|---|---:|---:|---:|---|---|
| **Pre-2022 Human Japanese Papers (All 11 KAKEN Fields)** | **60,597** | **3** (False Positive) | **0.005%** | **0.002% – 0.015%** | Upper 95% CI < 0.16% in every KAKEN division |
| **Untouched One-Shot Final Holdout** | **34,816** | **2** (False Positive) | **0.006%** | **0.002% – 0.021%** | Evaluated once after locking all rules/thresholds |
| **Estimated Non-Native Japanese Authors** | **2,938** | **0** (False Positive) | **0.00%** | **0.00% – 0.13%** | Zero false positives on non-native academic prose |
| **Unseen-Topic AI Papers (Claude + GPT + Gemini)** | **770** | **766** (Detected) | **99.5%** | **98.67% – 99.80%** | 0 papers misclassified as "Human-like" (4 inconclusive) |
| **Dec 2026 Claude Hard-Negative Genre Stress Test** | **469** | **448 doc / 466 @600c** | **95.5% / 99.4%** | **93.25%–97.05% (doc)** | Fable/Opus/Sonnet across 6 hard genres; 0 "Human-like" |
| **Short-Text Cuts (100 / 300 / 600 chars, AI)** | **992 / 992 / 895** | **403 / 849 / 866** | **40.6% / 85.6% / 96.8%** | Human FP: **4 / 14,453** | <200-char snippets lose sensitivity; use full PDF/Word |
| **AI-Rewritten Human Papers (LGR + Rewrite Notice)** | **175** | **0 AI / 17 Notice** | **9.71% Notice** | **6.15% – 15.01%** | "Human-like" cut from 91→8 via LGR; 167 inconclusive |

---

## リポジトリ構成とゼロ依存・再現スクリプト実行方法（Repository Structure & Reproduction）

著作権保護および回避手引き化防止のため、本リポジトリには**論文本文・タイトル・著者名・内部モデル重み・閾値は一切含めず**、第三者がすべての比率と二側95% Wilson信頼区間（$z = 1.96$）を標準ライブラリのみで検証・再計算できる集計CSV/JSONとスクリプトを収録しています。

```text
ja-academic-ai-detect-benchmark-2026/
├── data/
│   ├── kaken_11fields_human_60597.csv       # 科研費11大区分・8論文種別・非母語2,938本・最終ホールドアウト34,816本
│   ├── kaken_11fields_human_60597.json      # 上記の構造化JSON（誤判定3本の構造的特徴サマリー付）
│   ├── ai_papers_770_and_short_length.csv   # AI論文770本・短文50〜600字・AI書き直し175本・2026-12追加Claude469本
│   ├── ai_papers_770_and_short_length.json  # 上記の構造化JSON（モデル系統別・ジャンル別集計）
│   └── published_rival_benchmarks_2026_12.csv # Turnitin/GPTZero/Pangram/Originality.ai/国内ツールの一次出典比較表
├── scripts/
│   ├── reproduce_wilson_ci_tables.py        # 外部依存ゼロ：全45区間の二側95% Wilson信頼区間を検算・Markdown表出力
│   └── generate_charts.py                   # Pillowによる実測グラフPNG再生成スクリプト
├── assets/
│   ├── social_preview_1280x640.png          # GitHub Social Preview（1280x640）
│   ├── kaken_11fields_fp_chart.png          # 科研費11大区分別 誤判定率＆Wilson 95%信頼区間上限グラフ
│   └── length_vs_detection_chart.png        # 文字数別AI検出率＆機械的ヒューマナイズ耐性グラフ
├── README.md                                # 日本語ドキュメント（本ファイル）
├── README_EN.md                             # 英語ドキュメント（English Documentation & FAQ）
└── LICENSE                                  # MIT License
```

Python 3.9以上（外部パッケージ不要）で以下のコマンドを実行すると、全データセットの二側95% Wilson信頼区間が誤差ゼロで一致することを検証し、Markdown集計表を出力できます。

```bash
# 全45コホートのWilson 95%信頼区間を自動検算（ドリフトゼロ確認）
python scripts/reproduce_wilson_ci_tables.py --check

# Markdown形式の集計サマリー表を標準出力へ再生成
python scripts/reproduce_wilson_ci_tables.py
```

---

## 1. 2022年以前の日本語論文60,597本（科研費11大区分・8論文種別）誤判定率データ

ChatGPT公開前（2022年より前）に発表された重複除外済みの日本語論文 **60,597本**（学習・閾値調整・規則設計への使用ゼロ、判定不能0本）における分野別・論文種別別の実測結果です（データ原本: `data/kaken_11fields_human_60597.csv`）。

![科研費11大区分すべてで誤判定率の95%信頼区間上限が1%未満](./assets/kaken_11fields_fp_chart.png)

### 科研費11大区分別の誤判定数と二側95% Wilson信頼区間（2026-12-11測定）

| 科研費の大区分 | 判定論文数 ($n$) | 誤って「AIに近い」 ($k$) | 実測誤判定率 | Wilson 95%信頼区間 | 「AI書き直し疑い」誤表示 |
|---|---:|---:|---:|---|---:|
| A 人文社会系 | 15,794本 | 0本 | 0.00% | 0.00% 〜 0.02% | 5本 |
| B 数学・物理・地球惑星 | 3,853本 | 1本 | 0.03% | 0.005% 〜 0.15% | 0本 |
| C 機械・電気・土木・建築・防災 | 4,465本 | 1本 | 0.02% | 0.004% 〜 0.13% | 0本 |
| D 材料・化学工学・応用物理・医工学 | 3,831本 | 0本 | 0.00% | 0.00% 〜 0.10% | 0本 |
| E 化学 | 3,849本 | 0本 | 0.00% | 0.00% 〜 0.10% | 0本 |
| F 農学・獣医・畜産 | 6,050本 | 0本 | 0.00% | 0.00% 〜 0.06% | 0本 |
| G 生物学・神経科学 | 3,787本 | 1本 | 0.03% | 0.005% 〜 0.15% | 0本 |
| H 薬学・病理・感染免疫 | 3,853本 | 0本 | 0.00% | 0.00% 〜 0.10% | 0本 |
| I 医学・看護・スポーツ健康 | 7,094本 | 0本 | 0.00% | 0.00% 〜 0.05% | 0本 |
| J 情報学 | 4,241本 | 0本 | 0.00% | 0.00% 〜 0.09% | 1本 |
| K 環境学 | 3,780本 | 0本 | 0.00% | 0.00% 〜 0.10% | 3本 |
| **合計（全11大区分）** | **60,597本** | **3本** | **0.005%** | **0.002% 〜 0.015%** | **9本（0.015%）** |

- **論文種別（8種別）内訳**: 原著論文 `39,358本中2本`（上限0.019%）、紀要 `7,709本中0本`（上限0.05%）、総説 `4,000本中0本`（上限0.10%）、学位論文 `3,277本中1本`（上限0.17%）、学会予稿 `2,542本中0本`（上限0.15%）、研究ノート `2,226本中0本`（上限0.17%）、症例報告 `1,341本中0本`（上限0.29%）、ガイドライン `144本中0本`（上限2.60%）。
- **誤判定3本の共通構造**: 3本はいずれも理工・生物系論文（2019年 数学・物理・地球惑星系の原著論文1本、2017年 機械・電気・土木・建築・防災系の原著論文1本、2021年 生物学・神経科学系の学位論文1本）で、**全14〜21章のうち1章（1〜8区間）のみ**が反応し、数式・図表・英語段落が多く日本語の地の文が5〜7割にとどまる論文でした。

---

## 2. 未学習AI論文770本・短文感度・AI書き直し175本・2026年12月追加Claude難関ジャンル469本検証

同じロック済み判定器におけるAI執筆文の検出率と、文字数・加工有無による感度変化です（データ原本: `data/ai_papers_770_and_short_length.csv`）。

![文字数別AI検出率と人らしく機械加工したAI文への耐性](./assets/length_vs_detection_chart.png)

| 検証カテゴリ・条件 | 判定数 ($n$) | 「AIに近い」検出 ($k$) | 検出率（Wilson 95%信頼区間） | 「人に近い」誤認 | 備考・弱点の明示 |
|---|---:|---:|---|---:|---|
| **AI論文丸ごと：Claude（Anthropic）** | 418本 | **415本** | **99.3%**（97.91%〜99.76%） | **0本** | 見逃し3本はいずれも症例報告（「どちらとも言えない」） |
| **AI論文丸ごと：GPT（OpenAI）** | 231本 | **231本** | **100.0%**（98.37%〜100.00%） | **0本** | 未学習テーマ195本＋症例報告36本 |
| **AI論文丸ごと：Gemini（Google）** | 121本 | **120本** | **99.2%**（95.47%〜99.85%） | **0本** | 見逃し1本も「どちらとも言えない」 |
| **AI論文丸ごと：全3系統合計** | **770本** | **766本** | **99.5%**（98.67%〜99.80%） | **0本** | 半角句読点置換360本でも359本（99.7%）検出 |
| **2026-12追加：難関6ジャンルClaude論文** | **469本** | **論文448 / 600字466** | **95.5% / 99.4%** | **0本** | Fable 249・Opus 145・Sonnet 75（症例・数理・敵対的改稿等） |
| **短文 600字**（標準AI / 機械加工AI） | 895本 | **866本 / 816本** | **96.8% / 91.2%** | **0本** | 人の論文3,611本での誤判定0本（上限0.11%） |
| **短文 300字**（標準AI / 機械加工AI） | 992本 | **849本 / 757本** | **85.6% / 76.3%** | **0本** | 人の論文3,614本での誤判定1本（上限0.16%） |
| **短文 200字**（標準AI / 機械加工AI） | 992本 | **717本 / 572本** | **72.3% / 57.7%** | **0本** | 人の論文3,614本での誤判定0本（上限0.11%） |
| **短文 100字**（標準AI / 機械加工AI） | 992本 | **403本 / 162本** | **40.6% / 16.3%** | **0本** | 人の論文3,614本での誤判定3本（上限0.24%） |
| **超短文 50字**（評価用カット） | 500本 | **45本** | **9.0%**（6.79%〜11.83%） | **0本** | 50字未満は安全設計により「人に近い」を非表示 |
| **非論文AI説明文（Claude Code）** | 3,649か所 | **3,181か所** | **87.2%**（86.05%〜88.22%） | **0か所** | 人の非論文一般文章4,150か所での誤判定0か所 |
| **人の論文のAI書き直し（LGR評価）** | 175本 | **AI判定0 / 疑い17** | **書き直し疑い 9.71%** | **8本**（旧91本） | 167本を「どちらとも言えない」へ安全側誘導 |

---

## 3. 主要AI文章判定サービスの日本語公開データ・料金比較（一次出典ベース）

各サービスの公式発表・ヘルプ・ブログ・料金表における日本語対応と日本語論文誤判定率の公表状況です（データ原本: `data/published_rival_benchmarks_2026_12.csv`、外貨参考換算 1 USD = 155 JPY、詳細出典リンクは https://bunshokarte.com/compare にも掲載）。

| サービス名 | 日本語対応の公表内容 | 日本語学術論文での誤判定率公表 | 公開料金（確認日時点） | 一次出典確認日 |
|---|---|---|---|---|
| **文章カルテ** (`bunshokarte.com`) | 日本語文章のみで開発・日本語論文で検証。PDF/Word（10MB・200p）章別診断（参考文献・数式・引用自動除外） | **公表あり**：2022年以前日本語論文 **60,597本中3本（0.005%）**、非母語2,938本中0本 | 無料・登録不要でお試し可（1日回数上限あり）／個人 **月980円**／研究室・法人 **月3,980円**（請求書対応）先行受付中 | 2026-12-11 / 12-22 |
| **Turnitin** | 2025-04-02に日本語提出物AI判定開始を発表（Originality / iThenticate別料金追加） | **公表確認できず**（英語はAI率20%超文書で誤判定1%未満と2023-05-23公表） | 教育機関向け契約（個人向け公開価格なし） | 2026-11-30 |
| **GPTZero** | 2025-10-31記事で学習データへの日本語追加を記載 | **公表確認できず**（言語別表にオランダ語1%・中国語0.6%はあるが日本語行なし） | Premium 月払い **23.99 USD**／年払い **月12.99 USD** | 2026-12-02 |
| **Pangram** | 日本語を含む24言語対応 | **論文での数値は未確認**（2025-09-15ブログに商品レビュー0.015%・日本語Wikipedia 0.02%） | Individual 月払い **20 USD**／年払い **月15 USD**（機関価格非公開） | 2026-12-02 |
| **Originality.ai** | 日本語を含む30以上（ヘルプ31）言語対応 | **現行モデルは未確認**（旧2.4%は2026年10月終了の旧多言語モデル値） | Pro 月払い **14.95 USD**／年払い **月12.95 USD** | 2026-12-02 |
| **ユーザーローカル / LUFT** | 日本語Webテキスト判定（500字以上 / 100字以上推奨） | **いずれも誤判定率の公表確認できず** | 無料 | 2026-12-02 |

---

## 4. 方法論・著作権保護・利用上の重大な限界（「判定結果は証拠ではありません」）

1. **判定結果はAI使用や不正の証拠ではありません**：どれほど偽陽性率を下げても（60,597本中3本）、統計的AI判定は語の予測しやすさの分布的近さを示す補助的手がかりにすぎません。成績評価・査読却下・懲戒処分・記事検収の単独根拠として絶対に使用せず、執筆履歴・下書き・口頭確認と組み合わせてください。
2. **数式・図表が多い論文の単一章反応への注意**：誤判定3本はいずれも14〜21章中1章のみが反応したケースでした。PDF/Word診断で全体の1章のみが高く出た場合は誤判定の可能性を考慮してください。
3. **短文（200字未満）・定型的な症例報告・AI推敲文の限界**：100字ではAI検出率が約4割（40.6%）にとどまり、人の下書きをAIが整えた文章（175本検証）の大部分（167本）は「どちらとも言えない」となります。
4. **著作権コンプライアンスとプライバシー（データ保存ゼロ）**：本リポジトリは統計集計値のみを公開しており、著作権保護下の論文本文は一切含みません。また `bunshokarte.com` 本体の診断でも、入力された文章・PDF・Wordファイルはディスクやログに一切保存されず、AI学習にも使われず、判定完了と同時に消去されます。

---

## よくある質問（FAQ）

### Q1. 日本語の論文やレポートを無料・登録不要で章ごとにAIチェックできますか？
はい。https://bunshokarte.com では無料・登録不要でお試し可能です（PDF/Word 10MB・200ページまで章別診断に対応し、参考文献・数式・図表キャプション・英文要旨・長い引用を自動除外します。使いすぎ防止の1日回数上限があり、継続・大量検収向けに個人プラン月980円／研究室・法人プラン月3,980円［請求書対応］を https://bunshokarte.com/pricing#waitlist で先行受付中です）。

### Q2. 日本語を母語としない留学生・研究者の論文はAIと誤判定されやすくありませんか？
英語圏のAIチェッカーでは非母語話者の誤判定が問題視されていますが、本ベンチマークで氏名表記から日本語非母語話者と推定される書き手の2022年以前の日本語論文 **2,938本** を検証した結果、誤って「AIに近い」と判定された論文は **0本（0.00%、二側95% Wilson信頼区間上限 0.13%）** でした。

### Q3. Webメディア編集部や出版社での大量原稿検収・請求書払いに使えますか？
はい。大学研究室・ゼミでの卒論・レポート確認だけでなく、Webメディア編集部やコンテンツ制作現場での納品原稿検収にも対応しています。編集・メディアチーム向けの運用案内は https://bunshokarte.com/media を、法人・研究室向けの請求書払いプラン先行受付は https://bunshokarte.com/pricing#waitlist をご参照ください。

### Q4. 単調な学術日本語を事実や引用を変えずに推敲するツールはありますか？
事実・数値・引用・専門用語を保持したまま自然な学術日本語へ整えて差分比較できる推敲アシスタントおよび公式Chrome拡張（Manifest V3・閲覧履歴収集ゼロ）を https://bunshokarte.com/extension で公開しています。

### Q5. このベンチマークデータを論文・技術記事・社内資料で引用してもよいですか？
はい。本リポジトリの集計データ（`data/`）および再現コード（`scripts/`）は **MIT License**（[LICENSE](./LICENSE)）で公開しています。出典として `文章カルテ運営 (https://bunshokarte.com/accuracy)` および本リポジトリ URL（`https://github.com/sosakubito-cyber/ja-academic-ai-detect-benchmark-2026`）を明記のうえ自由にご利用ください。
