#!/usr/bin/env python3
"""Zero-dependency reproduction of two-sided 95% Wilson confidence intervals and Markdown tables.

Reads aggregate empirical counts from `data/kaken_11fields_human_60597.json` and
`data/ai_papers_770_and_short_length.json`, verifies every two-sided 95% Wilson score
confidence interval (`z = 1.96`), and prints reproducible Markdown summary tables.

Usage:
    python scripts/reproduce_wilson_ci_tables.py
    python scripts/reproduce_wilson_ci_tables.py --check
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def wilson_95ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Two-sided 95% Wilson score confidence interval (exact formula used by bunshokarte.com)."""
    if n <= 0:
        return 0.0, 1.0
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def fmt_pct(x: float, nd: int = 2) -> str:
    """Format proportion as percentage string matching bunshokarte.com display precision."""
    if nd == 2 and 0.0 < x < 0.00022:
        nd = 3
    return f"{100.0 * x:.{nd}f}%"


def verify_row(label: str, k: int, n: int, expected_lo: float, expected_hi: float, tol: float = 1e-6) -> None:
    lo, hi = wilson_95ci(k, n)
    if abs(lo - expected_lo) > tol or abs(hi - expected_hi) > tol:
        raise AssertionError(
            f"Wilson CI mismatch for {label} ({k}/{n}): "
            f"computed=({lo:.8f}, {hi:.8f}) vs recorded=({expected_lo:.8f}, {expected_hi:.8f})"
        )


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Wilson 95% CI summary tables from data/*.json.")
    parser.add_argument("--check", action="store_true", help="Verify numerical consistency and exit 0.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    human_data = load_json(repo_root / "data" / "kaken_11fields_human_60597.json")
    ai_data = load_json(repo_root / "data" / "ai_papers_770_and_short_length.json")

    checked = 0

    for row in human_data["kaken_11_fields"]:
        verify_row(
            row["field_ja"],
            int(row["false_high_k"]),
            int(row["judged_n"]),
            float(row["wilson_95ci_low"]),
            float(row["wilson_95ci_high"]),
        )
        checked += 1

    for row in human_data["paper_8_types"]:
        verify_row(
            row["type_ja"],
            int(row["false_high_k"]),
            int(row["judged_n"]),
            float(row["wilson_95ci_low"]),
            float(row["wilson_95ci_high"]),
        )
        checked += 1

    for row in human_data["validation_cohorts"]:
        verify_row(
            row["cohort_id"],
            int(row["false_high_k"]),
            int(row["judged_n"]),
            float(row["wilson_95ci_low"]),
            float(row["wilson_95ci_high"]),
        )
        checked += 1

    for row in ai_data["ai_full_papers_by_family"]:
        verify_row(
            row["family"],
            int(row["detected_high_k"]),
            int(row["judged_n"]),
            float(row["wilson_95ci_low"]),
            float(row["wilson_95ci_high"]),
        )
        checked += 1

    for row in ai_data["short_text_length_sensitivity"]:
        verify_row(
            f"short_human_{row['length_chars']}",
            int(row["human_false_high_k"]),
            int(row["human_judged_n"]),
            float(row["human_wilson_95ci_low"]),
            float(row["human_wilson_95ci_high"]),
        )
        verify_row(
            f"short_ai_{row['length_chars']}",
            int(row["ai_detected_high_k"]),
            int(row["ai_judged_n"]),
            float(row["ai_wilson_95ci_low"]),
            float(row["ai_wilson_95ci_high"]),
        )
        checked += 2

    if args.check:
        print(f"OK: Verified {checked} two-sided 95% Wilson confidence intervals with zero drift.")
        return 0

    print("### Table 1: Pre-2022 Human Japanese Academic Papers by KAKEN Broad Division (n = 60,597)\n")
    print("| KAKEN Broad Division | Judged (n) | False 'AI-like' (k) | Observed FPR | Wilson 95% CI | False Rewrite Notice |")
    print("|---|---:|---:|---:|---|---:|")
    for row in human_data["kaken_11_fields"]:
        n = int(row["judged_n"])
        k = int(row["false_high_k"])
        lo, hi = wilson_95ci(k, n)
        print(
            f"| {row['field_ja']} ({row['field_en']}) | {n:,} | {k} | "
            f"{fmt_pct(k / n)} | {fmt_pct(lo)} – {fmt_pct(hi)} | {int(row['rewrite_notice_k'])} |"
        )
    tot = next(r for r in human_data["validation_cohorts"] if r["cohort_id"] == "corpus4_human_total_60597")
    tn, tk = int(tot["judged_n"]), int(tot["false_high_k"])
    tlo, thi = wilson_95ci(tk, tn)
    print(
        f"| **Total (All 11 KAKEN Divisions)** | **{tn:,}** | **{tk}** | "
        f"**{fmt_pct(tk / tn)}** | **{fmt_pct(tlo)} – {fmt_pct(thi)}** | **{int(tot['rewrite_notice_k'])}** |"
    )

    print("\n### Table 2: Unseen-Topic AI Academic Papers & Short-Text Length Sensitivity\n")
    print("| Cohort / Condition | Judged (n) | Detected 'AI-like' (k) | Detection Rate | Wilson 95% CI | False 'Human-like' |")
    print("|---|---:|---:|---:|---|---:|")
    for row in ai_data["ai_full_papers_by_family"]:
        n = int(row["judged_n"])
        k = int(row["detected_high_k"])
        lo, hi = wilson_95ci(k, n)
        print(
            f"| Full Paper: {row['family']} | {n:,} | {k:,} | "
            f"{100.0 * k / n:.1f}% | {100.0 * lo:.2f}% – {100.0 * hi:.2f}% | {int(row['false_human_like_low_k'])} |"
        )
    for row in ai_data["short_text_length_sensitivity"]:
        n = int(row["ai_judged_n"])
        k = int(row["ai_detected_high_k"])
        lo, hi = wilson_95ci(k, n)
        print(
            f"| Short Cut: {int(row['length_chars'])} chars | {n:,} | {k:,} | "
            f"{100.0 * k / n:.1f}% | {100.0 * lo:.2f}% – {100.0 * hi:.2f}% | {int(row['ai_false_human_like_low_k'])} |"
        )

    print(f"\nVerified {checked} Wilson two-sided 95% confidence intervals (z = 1.96).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
