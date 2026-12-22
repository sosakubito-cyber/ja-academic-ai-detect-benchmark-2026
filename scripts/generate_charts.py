#!/usr/bin/env python3
"""Generate publication-grade academic editorial figures from `data/*.json`.

Produces 2x-supersampled anti-aliased PNG charts in `assets/`:
  1. `assets/kaken_11fields_fp_chart.png` (1600x960)
  2. `assets/length_vs_detection_chart.png` (1600x920)

Requires Pillow (`pip install Pillow`). Uses system Japanese fonts (BIZ UDPGothic / Noto Sans CJK).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

PALETTE = {
    "paper": (251, 250, 248),       # #FBFAF8 warm archival paper
    "panel": (255, 255, 255),       # #FFFFFF figure stage
    "border": (222, 218, 212),      # #DEDAD4 hairline border
    "grid": (236, 233, 228),        # #ECE9E4 subtle gridline
    "ink": (25, 23, 21),            # #191715 primary ink
    "sub": (85, 81, 76),            # #55514C secondary ink
    "muted": (124, 119, 112),       # #7C7770 caption ink
    "teal": (14, 124, 123),         # #0E7C7B primary empirical accent
    "teal_soft": (214, 237, 236),   # #D6EDEC CI bar fill
    "navy": (30, 58, 95),           # #1E3A5F secondary series
    "brick": (179, 38, 30),         # #B3261E reference threshold / false positive dot
    "brick_soft": (249, 233, 231),
    "track": (243, 241, 237),
}


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if bold:
        candidates = [
            ("C:/Windows/Fonts/BIZ-UDGothicB.ttc", 1),
            ("C:/Windows/Fonts/BIZ-UDGothicB.ttc", 0),
            ("C:/Windows/Fonts/meiryob.ttc", 0),
            ("C:/Windows/Fonts/NotoSansJP-VF.ttf", 0),
            ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
            ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
            ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
        ]
    else:
        candidates = [
            ("C:/Windows/Fonts/BIZ-UDGothicR.ttc", 1),
            ("C:/Windows/Fonts/BIZ-UDGothicR.ttc", 0),
            ("C:/Windows/Fonts/meiryo.ttc", 0),
            ("C:/Windows/Fonts/NotoSansJP-VF.ttf", 0),
            ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
            ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
            ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
        ]
    for fp, idx in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size, index=idx)
            except OSError:
                continue
    return ImageFont.load_default()


def tsize(draw: ImageDraw.ImageDraw, text: str, font: Any) -> tuple[int, int]:
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]


def fit_font(
    draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int = 14, bold: bool = True
) -> Any:
    sz = start_size
    while sz >= min_size:
        f = load_font(sz, bold=bold)
        w, _ = tsize(draw, text, f)
        if w <= max_width:
            return f
        sz -= 2
    return load_font(min_size, bold=bold)


def draw_dashed_vline(
    draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int], dash: int = 16, gap: int = 12, width: int = 4
) -> None:
    y = y0
    while y < y1:
        draw.line([(x, y), (x, min(y + dash, y1))], fill=color, width=width)
        y += dash + gap


def render_kaken_chart(human_data: dict[str, Any], out_path: Path) -> None:
    S = 2
    W, H = 1600, 960
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), PALETTE["paper"])
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, w, 12], fill=PALETTE["teal"])

    pad_x = 60 * S
    content_w = w - 2 * pad_x

    kicker = "EMPIRICAL FALSE-POSITIVE BENCHMARK · 60,597 PRE-2022 JAPANESE ACADEMIC PAPERS (2026-12-11)"
    title = "科研費11大区分すべてで誤判定率の95%信頼区間上限が1%未満（最大0.15%）"
    sub = "学習・閾値調整に未使用の2022年以前の日本語論文 60,597本（誤判定 合計3本 = 0.005%、二側95% Wilson信頼区間 0.002%〜0.015%）"

    f_kicker = fit_font(draw, kicker, content_w, 21 * S, bold=True)
    f_title = fit_font(draw, title, content_w, 36 * S, bold=True)
    f_sub = fit_font(draw, sub, content_w, 21 * S, bold=False)
    f_row_b = load_font(21 * S, bold=True)
    f_row_r = load_font(19 * S, bold=False)
    f_small_b = load_font(18 * S, bold=True)
    f_small_r = load_font(17 * S, bold=False)

    draw.text((pad_x, 30 * S), kicker, font=f_kicker, fill=PALETTE["teal"])
    draw.text((pad_x, 64 * S), title, font=f_title, fill=PALETTE["ink"])
    draw.text((pad_x, 114 * S), sub, font=f_sub, fill=PALETTE["sub"])

    panel_y0 = 160 * S
    panel_y1 = h - 72 * S
    draw.rounded_rectangle([pad_x, panel_y0, w - pad_x, panel_y1], radius=18 * S, fill=PALETTE["panel"], outline=PALETTE["border"], width=3)

    lx0 = pad_x + 26 * S
    cnt_right = pad_x + 545 * S
    px0 = pad_x + 580 * S
    px1 = w - pad_x - 310 * S
    rx1 = w - pad_x - 26 * S

    header_y = panel_y0 + 20 * S
    draw.text((lx0, header_y), "科研費の大区分（11分野 ＋ 特別検証群）", font=f_small_b, fill=PALETTE["sub"])
    cw_hdr, _ = tsize(draw, "判定本数（誤判定）", f_small_b)
    draw.text((cnt_right - cw_hdr, header_y), "判定本数（誤判定）", font=f_small_b, fill=PALETTE["sub"])
    draw.text((px0, header_y), "実測誤判定率（●）と95%信頼区間上限（帯）［0%〜1.00%］", font=f_small_b, fill=PALETTE["sub"])
    rw_hdr, _ = tsize(draw, "実測率［95%上限］", f_small_b)
    draw.text((rx1 - rw_hdr, header_y), "実測率［95%上限］", font=f_small_b, fill=PALETTE["sub"])

    sep_y = panel_y0 + 54 * S
    draw.line([(pad_x + 20 * S, sep_y), (w - pad_x - 20 * S, sep_y)], fill=PALETTE["border"], width=2)

    rows_to_plot = []
    for r in human_data["kaken_11_fields"]:
        rows_to_plot.append({
            "label": r["field_ja"],
            "n": int(r["judged_n"]),
            "k": int(r["false_high_k"]),
            "lo": float(r["wilson_95ci_low"]) * 100.0,
            "hi": float(r["wilson_95ci_high"]) * 100.0,
            "is_summary": False,
        })
    cohorts = {r["cohort_id"]: r for r in human_data["validation_cohorts"]}
    tot = cohorts["corpus4_human_total_60597"]
    nn = cohorts["non_native_japanese_2938"]
    fh = cohorts["untouched_final_holdout_34816"]
    for label, c in [
        ("合計（全11大区分・独立評価）", tot),
        ("うち最終確認用（1回のみ集計）", fh),
        ("非母語話者と推定される論文", nn),
    ]:
        rows_to_plot.append({
            "label": label,
            "n": int(c["judged_n"]),
            "k": int(c["false_high_k"]),
            "lo": float(c["wilson_95ci_low"]) * 100.0,
            "hi": float(c["wilson_95ci_high"]) * 100.0,
            "is_summary": True,
        })

    plot_top = sep_y + 18 * S
    plot_bot = panel_y1 - 54 * S
    scale_max = 1.05

    def x_of(pct_val: float) -> int:
        clamped = max(0.0, min(pct_val, scale_max))
        return px0 + int((px1 - px0) * (clamped / scale_max))

    # Clean, non-overlapping bottom axis ticks: 0.00%, 0.25%, 0.50%, 0.75%, 1.00%
    for tick in [0.0, 0.25, 0.50, 0.75, 1.00]:
        tx = x_of(tick)
        if abs(tick - 1.00) < 1e-6:
            draw_dashed_vline(draw, tx, plot_top, plot_bot, PALETTE["brick"], dash=14 * S, gap=8 * S, width=4)
            lbl = "1.00%（英語圏目安）"
            lw, _ = tsize(draw, lbl, f_small_b)
            draw.text((tx - lw // 2, plot_bot + 14 * S), lbl, font=f_small_b, fill=PALETTE["brick"])
        else:
            draw.line([(tx, plot_top), (tx, plot_bot)], fill=PALETTE["grid"], width=2)
            lbl = f"{tick:.2f}%"
            lw, _ = tsize(draw, lbl, f_small_r)
            draw.text((tx - lw // 2, plot_bot + 14 * S), lbl, font=f_small_r, fill=PALETTE["muted"])

    n_rows = len(rows_to_plot)
    row_h = (plot_bot - plot_top) / n_rows

    for idx, r in enumerate(rows_to_plot):
        cy = int(plot_top + (idx + 0.5) * row_h)
        if idx == 11:
            sep2 = int(plot_top + idx * row_h) - 2 * S
            draw.line([(pad_x + 20 * S, sep2), (w - pad_x - 20 * S, sep2)], fill=PALETTE["border"], width=3)

        if r["is_summary"]:
            draw.rounded_rectangle(
                [pad_x + 16 * S, int(cy - row_h * 0.44), w - pad_x - 16 * S, int(cy + row_h * 0.44)],
                radius=8 * S,
                fill=(244, 248, 248),
            )

        font_lbl = f_row_b if r["is_summary"] else f_row_r
        _, lh = tsize(draw, r["label"], font_lbl)
        draw.text((lx0, cy - lh // 2 - 2 * S), r["label"], font=font_lbl, fill=PALETTE["ink"])

        cnt_str = f"{r['n']:,}本（{r['k']}本）"
        cnt_font = f_row_b if (r["k"] > 0 or r["is_summary"]) else f_row_r
        cw, ch = tsize(draw, cnt_str, cnt_font)
        draw.text((cnt_right - cw, cy - ch // 2 - 2 * S), cnt_str, font=cnt_font, fill=PALETTE["sub"])

        draw.rounded_rectangle([px0, cy - 5 * S, px1, cy + 5 * S], radius=4 * S, fill=PALETTE["track"])

        bx0 = x_of(r["lo"])
        bx1 = max(bx0 + 8 * S, x_of(r["hi"]))
        bar_col = PALETTE["navy"] if r["is_summary"] else PALETTE["teal"]
        draw.rounded_rectangle([bx0, cy - 11 * S, bx1, cy + 11 * S], radius=6 * S, fill=PALETTE["teal_soft"], outline=bar_col, width=3)
        draw.line([(bx1, cy - 14 * S), (bx1, cy + 14 * S)], fill=bar_col, width=5)

        obs_pct = (100.0 * r["k"] / r["n"]) if r["n"] else 0.0
        ox = x_of(obs_pct)
        dot_col = PALETTE["brick"] if r["k"] > 0 else PALETTE["teal"]
        r_dot = 8 * S
        draw.ellipse([ox - r_dot, cy - r_dot, ox + r_dot, cy + r_dot], fill=dot_col, outline=PALETTE["panel"], width=3)

        obs_txt = f"{obs_pct:.3f}%" if (0 < obs_pct < 0.022) else f"{obs_pct:.2f}%"
        hi_txt = f"{r['hi']:.3f}%" if (0 < r["hi"] < 0.022) else f"{r['hi']:.2f}%"
        val_str = f"{obs_txt}［上限 {hi_txt}］"
        vw, vh = tsize(draw, val_str, f_small_b)
        draw.text((rx1 - vw, cy - vh // 2 - 2 * S), val_str, font=f_small_b, fill=PALETTE["navy"] if r["is_summary"] else PALETTE["ink"])

    footer_l = "出典: 文章カルテ運営 (bunshokarte.com/accuracy) ｜ 判定器 DETECT15c+LGR+S3f+P1 ｜ github.com/sosakubito-cyber/ja-academic-ai-detect-benchmark-2026"
    f_foot = fit_font(draw, footer_l, content_w, 17 * S, bold=False)
    draw.text((pad_x, h - 46 * S), footer_l, font=f_foot, fill=PALETTE["muted"])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out_path, format="PNG", optimize=True)


def render_length_chart(ai_data: dict[str, Any], out_path: Path) -> None:
    S = 2
    W, H = 1600, 920
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), PALETTE["paper"])
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, w, 12], fill=PALETTE["teal"])
    pad_x = 60 * S
    content_w = w - 2 * pad_x

    kicker = "TEXT LENGTH SENSITIVITY & HUMANIZER ROBUSTNESS · MEASURED 2026-12-03 & 2026-12-11"
    title = "文章の長さ別・AI執筆文の検出率と「人らしく機械加工したAI文」への耐性"
    sub = "200字未満の短文では見逃しが急増（100字で41%、50字で9%）する一方、600字以上で97%、論文丸ごと（770本）では99.5%を検出"

    f_kicker = fit_font(draw, kicker, content_w, 21 * S, bold=True)
    f_title = fit_font(draw, title, content_w, 36 * S, bold=True)
    f_sub = fit_font(draw, sub, content_w, 21 * S, bold=False)
    f_b = load_font(22 * S, bold=True)
    f_small = load_font(17 * S, bold=False)
    f_small_b = load_font(18 * S, bold=True)

    draw.text((pad_x, 30 * S), kicker, font=f_kicker, fill=PALETTE["teal"])
    draw.text((pad_x, 64 * S), title, font=f_title, fill=PALETTE["ink"])
    draw.text((pad_x, 114 * S), sub, font=f_sub, fill=PALETTE["sub"])

    panel_y0 = 164 * S
    panel_y1 = h - 72 * S
    draw.rounded_rectangle([pad_x, panel_y0, w - pad_x, panel_y1], radius=18 * S, fill=PALETTE["panel"], outline=PALETTE["border"], width=3)

    leg_y = panel_y0 + 22 * S
    draw.rounded_rectangle([pad_x + 28 * S, leg_y + 3 * S, pad_x + 62 * S, leg_y + 24 * S], radius=5 * S, fill=PALETTE["teal"])
    draw.text((pad_x + 74 * S, leg_y), "標準のAI執筆文（「AIに近い」検出率）", font=f_small_b, fill=PALETTE["ink"])

    draw.rounded_rectangle([pad_x + 485 * S, leg_y + 3 * S, pad_x + 519 * S, leg_y + 24 * S], radius=5 * S, fill=PALETTE["navy"])
    draw.text((pad_x + 531 * S, leg_y), "人らしく機械加工・難関条件でのAI検出率", font=f_small_b, fill=PALETTE["ink"])

    draw.rounded_rectangle([pad_x + 1040 * S, leg_y + 3 * S, pad_x + 1074 * S, leg_y + 24 * S], radius=5 * S, fill=PALETTE["brick_soft"], outline=PALETTE["brick"], width=3)
    draw.text((pad_x + 1086 * S, leg_y), "人の論文での誤判定実績", font=f_small_b, fill=PALETTE["brick"])

    sep_y = panel_y0 + 62 * S
    draw.line([(pad_x + 20 * S, sep_y), (w - pad_x - 20 * S, sep_y)], fill=PALETTE["border"], width=2)

    short_map = {int(r["length_chars"]): r for r in ai_data["short_text_length_sensitivity"]}
    tot_ai = next(r for r in ai_data["ai_full_papers_by_family"] if r["family_id"] == "all_3_families_total")

    items = [
        {
            "title": "論文丸ごと",
            "sub": "未学習AI 770本",
            "std_pct": 100.0 * int(tot_ai["detected_high_k"]) / int(tot_ai["judged_n"]),
            "std_lbl": "99.5% (766/770)",
            "hum_pct": 99.36,
            "hum_lbl": "追加469本: 99.4%",
            "fp_lbl": "人60,597本中 3本 (0.005%)",
        },
        {
            "title": "短文 600字",
            "sub": "独立AI 895本",
            "std_pct": 100.0 * int(short_map[600]["ai_detected_high_k"]) / int(short_map[600]["ai_judged_n"]),
            "std_lbl": "96.8% (866/895)",
            "hum_pct": 100.0 * int(short_map[600]["humanized_ai_detected_high_k"]) / int(short_map[600]["ai_judged_n"]),
            "hum_lbl": "加工後 91.2%",
            "fp_lbl": "人3,611本中 誤判定0本",
        },
        {
            "title": "短文 300字",
            "sub": "独立AI 992本",
            "std_pct": 100.0 * int(short_map[300]["ai_detected_high_k"]) / int(short_map[300]["ai_judged_n"]),
            "std_lbl": "85.6% (849/992)",
            "hum_pct": 100.0 * int(short_map[300]["humanized_ai_detected_high_k"]) / int(short_map[300]["ai_judged_n"]),
            "hum_lbl": "加工後 76.3%",
            "fp_lbl": "人3,614本中 誤判定1本",
        },
        {
            "title": "短文 200字",
            "sub": "独立AI 992本",
            "std_pct": 100.0 * int(short_map[200]["ai_detected_high_k"]) / int(short_map[200]["ai_judged_n"]),
            "std_lbl": "72.3% (717/992)",
            "hum_pct": 100.0 * int(short_map[200]["humanized_ai_detected_high_k"]) / int(short_map[200]["ai_judged_n"]),
            "hum_lbl": "加工後 57.7%",
            "fp_lbl": "人3,614本中 誤判定0本",
        },
        {
            "title": "短文 100字",
            "sub": "独立AI 992本",
            "std_pct": 100.0 * int(short_map[100]["ai_detected_high_k"]) / int(short_map[100]["ai_judged_n"]),
            "std_lbl": "40.6% (403/992)",
            "hum_pct": 100.0 * int(short_map[100]["humanized_ai_detected_high_k"]) / int(short_map[100]["ai_judged_n"]),
            "hum_lbl": "加工後 16.3%",
            "fp_lbl": "人3,614本中 誤判定3本",
        },
        {
            "title": "超短文 50字",
            "sub": "評価用AI 500本",
            "std_pct": 100.0 * int(short_map[50]["ai_detected_high_k"]) / int(short_map[50]["ai_judged_n"]),
            "std_lbl": "9.0% (45/500)",
            "hum_pct": None,
            "hum_lbl": "50字未満は「人に近い」非表示",
            "fp_lbl": "人2,000本中 誤判定1本",
        },
    ]

    # Strict non-overlapping 4-column grid:
    # Col 1 (Label): pad_x + 28 -> pad_x + 225
    # Col 2 (0-100% Bar Track): pad_x + 235 -> w - pad_x - 565
    # Col 3 (Exact Value Text): w - pad_x - 545 -> w - pad_x - 320
    # Col 4 (Human FP Pill): right-aligned to w - pad_x - 28 (width ~280)
    lx0 = pad_x + 28 * S
    bx0 = pad_x + 235 * S
    bx1 = w - pad_x - 565 * S
    vx0 = bx1 + 20 * S
    rx1 = w - pad_x - 28 * S

    plot_top = sep_y + 18 * S
    plot_bot = panel_y1 - 52 * S

    for tick in [0, 20, 40, 60, 80, 100]:
        tx = bx0 + int((bx1 - bx0) * (tick / 100.0))
        draw.line([(tx, plot_top), (tx, plot_bot)], fill=PALETTE["grid"], width=2)
        tl = f"{tick}%"
        tw, _ = tsize(draw, tl, f_small)
        draw.text((tx - tw // 2, plot_bot + 12 * S), tl, font=f_small, fill=PALETTE["muted"])

    row_h = (plot_bot - plot_top) / len(items)
    for idx, it in enumerate(items):
        y_top = int(plot_top + idx * row_h)
        cy = int(y_top + row_h * 0.5)
        if idx > 0:
            draw.line([(pad_x + 22 * S, y_top), (w - pad_x - 22 * S, y_top)], fill=PALETTE["grid"], width=2)

        draw.text((lx0, cy - 25 * S), it["title"], font=f_b, fill=PALETTE["ink"])
        draw.text((lx0, cy + 5 * S), it["sub"], font=f_small, fill=PALETTE["muted"])

        # Standard AI bar + dedicated right column value label (zero bar overlap!)
        b1_y0 = cy - 25 * S
        b1_y1 = b1_y0 + 21 * S
        draw.rounded_rectangle([bx0, b1_y0, bx1, b1_y1], radius=6 * S, fill=PALETTE["track"])
        w1 = max(10 * S, int((bx1 - bx0) * (it["std_pct"] / 100.0)))
        draw.rounded_rectangle([bx0, b1_y0, bx0 + w1, b1_y1], radius=6 * S, fill=PALETTE["teal"])
        draw.text((vx0, b1_y0 - 2 * S), it["std_lbl"], font=f_small_b, fill=PALETTE["teal"])

        # Second row (Humanized AI bar or note)
        b2_y0 = cy + 5 * S
        b2_y1 = b2_y0 + 19 * S
        if it["hum_pct"] is not None:
            draw.rounded_rectangle([bx0, b2_y0, bx1, b2_y1], radius=6 * S, fill=PALETTE["track"])
            w2 = max(10 * S, int((bx1 - bx0) * (it["hum_pct"] / 100.0)))
            draw.rounded_rectangle([bx0, b2_y0, bx0 + w2, b2_y1], radius=6 * S, fill=PALETTE["navy"])
            draw.text((vx0, b2_y0 - 2 * S), it["hum_lbl"], font=f_small, fill=PALETTE["navy"])
        else:
            draw.text((vx0, b2_y0 - 2 * S), it["hum_lbl"], font=f_small, fill=PALETTE["muted"])

        # Human FP pill in Col 4
        fp_w, fp_h = tsize(draw, it["fp_lbl"], f_small_b)
        pill_w = fp_w + 26 * S
        pill_h = fp_h + 18 * S
        px_r0 = rx1 - pill_w
        py_r0 = cy - pill_h // 2
        draw.rounded_rectangle([px_r0, py_r0, rx1, py_r0 + pill_h], radius=pill_h // 2, fill=PALETTE["brick_soft"], outline=PALETTE["brick"], width=2)
        draw.text((px_r0 + 13 * S, py_r0 + 7 * S), it["fp_lbl"], font=f_small_b, fill=PALETTE["brick"])

    footer_l = "注: 100〜600字のどの長さでもAI文を「人に近い」と誤認した件数は0本 ｜ 判定結果は確率的な手がかりであり、不正やAI使用の証拠ではありません"
    f_foot = fit_font(draw, footer_l, content_w, 17 * S, bold=False)
    draw.text((pad_x, h - 46 * S), footer_l, font=f_foot, fill=PALETTE["muted"])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out_path, format="PNG", optimize=True)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    human_data = json.loads((repo_root / "data" / "kaken_11fields_human_60597.json").read_text(encoding="utf-8"))
    ai_data = json.loads((repo_root / "data" / "ai_papers_770_and_short_length.json").read_text(encoding="utf-8"))

    kaken_out = repo_root / "assets" / "kaken_11fields_fp_chart.png"
    len_out = repo_root / "assets" / "length_vs_detection_chart.png"
    render_kaken_chart(human_data, kaken_out)
    render_length_chart(ai_data, len_out)
    print(f"GENERATED {kaken_out}")
    print(f"GENERATED {len_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
