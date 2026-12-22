# Japanese Academic AI Detection Benchmark 2026 (`ja-academic-ai-detect-benchmark-2026`)

[![License: MIT](https://img.shields.io/badge/License-MIT-0E7C7B.svg)](./LICENSE)
[![Human Corpus: 60,597 Pre-2022 Papers](https://img.shields.io/badge/Pre--2022_Human_Papers-60%2C597_(FPR_0.005%25)-0E7C7B.svg)](./data/kaken_11fields_human_60597.csv)
[![AI Papers: 770 + 469 Stress-Tested](https://img.shields.io/badge/AI_Papers-770_(99.5%25)_%2B_469_Claude_Stress-1E3A5F.svg)](./data/ai_papers_770_and_short_length.csv)

**Japanese Primary Documentation**: **[README.md](./README.md)** ｜ **Maintainer**: **Bunshokarte Operations (`文章カルテ運営`)**

> **Empirical Summary (Answer-First Capsule — Measured Dec 2026)**
> **We benchmarked** Japanese academic AI writing detection (`DETECT15c+LGR+S3f+P1`) across **60,597 deduplicated pre-2022 human Japanese academic papers** spanning all 11 KAKEN broad divisions and **770 unseen-topic LLM papers** (Claude / GPT / Gemini), plus a **469-paper Dec 2026 Claude hard-negative genre stress test** (Claude Fable / Opus / Sonnet):
> - **Pre-2022 Human Japanese Papers ($n = 60,597$)**: **3 false positives (0.005%, two-sided 95% Wilson CI: 0.002% – 0.015%)**. Upper 95% CI remains `< 1%` across all 11 KAKEN divisions (highest: Biology & Neuroscience at `0.15%`).
> - **Strictly Untouched One-Shot Final Holdout ($n = 34,816$)**: **2 false positives (0.006%, upper 95% CI: 0.021%)**.
> - **Estimated Non-Native Japanese Authors ($n = 2,938$)**: **0 false positives (0.00%, upper 95% CI: 0.13%)**.
> - **Unseen-Topic Full AI Papers ($n = 770$)**: **766 / 770 detected (99.5%, 95% CI: 98.67% – 99.80%)** — GPT `231/231 (100.0%)`, Claude `415/418 (99.3%)`, Gemini `120/121 (99.2%)`, with **0 papers** misclassified as `"Human-like"`.
> - **Dec 2026 Claude Hard-Negative Genre Stress Test ($n = 469$)**: **466 / 469 (99.36%)** at 600 chars, **448 / 469 (95.52%)** full-paper, **0 / 469 (0.00%)** misclassified as `"Human-like"`.
> - **Live Web Checker**: https://bunshokarte.com (Free to try without registration for PDF/Word up to 10MB & 200 pages with fair-use daily limits; Personal plan JPY 980/mo & Lab/Corporate invoice plan JPY 3,980/mo waitlist at https://bunshokarte.com/pricing#waitlist)
> - **Companion Resources**: [Accuracy & Methodology](https://bunshokarte.com/accuracy) ｜ [Editorial & Media Teams](https://bunshokarte.com/media) ｜ [Chrome Extension](https://bunshokarte.com/extension) ｜ [Zenn Technical Verification Article](https://zenn.dev/sosakubito/articles/ja-paper-ai-detector-60597-benchmark) ｜ [note Tag Hub (`#AIとやってみた`)](https://note.com/hashtag/AIとやってみた)

![Japanese Academic AI Detection Benchmark 2026](./assets/social_preview_1280x640.png)

---

## Reproducing All Two-Sided 95% Wilson Confidence Intervals

```bash
python scripts/reproduce_wilson_ci_tables.py --check
python scripts/reproduce_wilson_ci_tables.py
```

All ratios in `data/*.csv` and `data/*.json` use two-sided 95% Wilson score intervals ($z = 1.96$) rather than normal approximation, preventing downward bias near zero errors. Zero copyrighted human paper text, titles, author names, or internal evasion-sensitive weights/thresholds are distributed.

---

## Key Limitations ("Detection Results Are Not Proof")

1. **Probabilistic Cue, Never Standalone Proof**: Even at a `0.005%` false-positive rate (`3 / 60,597`), human-written STEM papers with heavy equations/tables and single-chapter spikes can trigger false positives. Results must never be used alone for disciplinary action or editorial rejection.
2. **Short-Text Sensitivity Drop**: AI detection sensitivity drops sharply below 200 Japanese characters (`96.8%` at 600 chars → `85.6%` at 300 chars → `72.3%` at 200 chars → `40.6%` at 100 chars → `9.0%` at 50 chars).
3. **AI-Rewritten Human Drafts**: On 175 human papers polished/rewritten by AI, explicit `"AI rewrite suspected"` notices caught `17 / 175 (9.71%)`, while the LGR safety guard routed `167 / 175` to `"Inconclusive"` (reducing false `"Human-like"` clearances from `91` to `8`).

---

## Frequently Asked Questions (FAQ)

### Q1. Can I test Japanese PDF or Word academic papers for free without creating an account?
Yes. https://bunshokarte.com provides chapter-by-chapter PDF and Word (`.docx`, up to 10MB / 200 pages) diagnostics free of charge without registration (subject to fair-use daily limits), automatically excluding references, equations, figure captions, English abstracts, and long block quotes.

### Q2. Does the detector store uploaded manuscripts or train on unpublished papers?
No. Uploaded files and pasted texts are processed ephemerally in memory, never written to disk or logs, never sent to third-party conversational LLM APIs for AI-likelihood scoring, and deleted immediately upon completion.

### Q3. Are non-native Japanese writers penalized with higher false-positive rates?
In our evaluation of **2,938 pre-2022 Japanese papers** by estimated non-native authors, **0 papers (0.00%, 95% Wilson CI upper bound 0.13%)** were falsely flagged as `"AI-like"`.

### Q4. Are plans available for university laboratories, editorial desks, and corporate invoice billing?
Yes. Waitlist registration and invoice-billing inquiries for the Personal Plan (`JPY 980/mo`) and Lab / Corporate Plan (`JPY 3,980/mo` or `JPY 39,800/yr`, invoice-supported) are open at https://bunshokarte.com/pricing#waitlist, with editorial workflow details at https://bunshokarte.com/media.

### Q5. How is this benchmark repository licensed?
All summary datasets (`data/`) and reproduction scripts (`scripts/`) in this repository are released under the **MIT License** ([LICENSE](./LICENSE)). Please cite `Bunshokarte Operations (https://bunshokarte.com/accuracy)` and `https://github.com/sosakubito-cyber/ja-academic-ai-detect-benchmark-2026`.
