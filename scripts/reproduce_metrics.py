#!/usr/bin/env python3
"""
Reproduce and verify key empirical statistics for:
  Huber, M. (2026). Tracking, consent, mobile UX, and AI crawlers on 972 Google Ads
  advertiser websites in Germany (Technical Report No. FW-TR-2026-01, Version 1.0).
  DOI: https://doi.org/10.5281/zenodo.24899638

Zero external dependencies (Python 3.9+ standard library only).
Run from repository root:
  python scripts/reproduce_metrics.py
"""

from __future__ import annotations

import csv
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

Z_95 = 1.959963984540054


def wilson_ci(k: int, n: int, z: float = Z_95) -> tuple[float, float, float]:
    """Return (pct, ci_low_pct, ci_high_pct) rounded to 1 decimal place."""
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (
        round(p * 100.0, 1),
        round(max(0.0, center - half) * 100.0, 1),
        round(min(1.0, center + half) * 100.0, 1),
    )


def midranks(values: list[float]) -> list[float]:
    """Compute average (mid) ranks for Spearman correlation."""
    n = len(values)
    indexed = sorted(enumerate(values), key=lambda x: x[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for m in range(i, j + 1):
            ranks[indexed[m][0]] = avg_rank
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    """Compute Spearman rank correlation rho using midranks."""
    rx = midranks(xs)
    ry = midranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den_x = math.sqrt(sum((a - mx) ** 2 for a in rx))
    den_y = math.sqrt(sum((b - my) ** 2 for b in ry))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num / (den_x * den_y)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    csv_path = repo_root / "data" / "analyse-datensatz-studie-2026-v1.0.csv"
    agg_path = repo_root / "data" / "aggregate-daten-studie-2026-v1.0.json"

    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    agg = json.loads(agg_path.read_text(encoding="utf-8"))

    n = len(rows)
    assert n == 972, f"Expected 972 rows, got {n}"
    overall = agg["overall_kpis"]

    checks: list[tuple[str, int, int, str | None]] = [
        ("Tier 1 Cold-Load tracking (all)", sum(r["cold_tier1"] == "1" for r in rows), n, "tier1_cold"),
        ("Tier 1 tracking cookies", sum(r["cold_tracking_cookies"] == "1" for r in rows), n, None),
        ("Tier 2 denied pings (marginal)", sum(r["cold_denied_ping_any"] == "1" for r in rows), n, "tier2_denied_ping"),
        ("Tier 3 tag loaders (marginal)", sum(r["cold_loader_any"] == "1" for r in rows), n, "tier3_loader_only"),
        ("CMP detected", sum(r["cmp_detected"] == "1" for r in rows), n, "cmp_detected"),
        (
            "No layer-1 reject (of detected CMPs)",
            sum(r["first_layer_reject_missing"] == "1" for r in rows if r["cmp_detected"] == "1"),
            sum(r["cmp_detected"] == "1" for r in rows),
            "first_layer_reject_missing_of_cmp",
        ),
        (
            "Server-side tracking (sGTM any)",
            sum(r["sgtm_classification"] != "no_sgtm_detected" for r in rows),
            n,
            "sgtm_any",
        ),
        (
            "sGTM subdomain IP mismatch (of all)",
            sum(r["sgtm_classification"] == "subdomain_ip_mismatch_7d_cap" for r in rows),
            n,
            "sgtm_ip_mismatch_all",
        ),
        (
            "sGTM subdomain IP mismatch (of sGTM)",
            sum(r["sgtm_classification"] == "subdomain_ip_mismatch_7d_cap" for r in rows),
            sum(r["sgtm_classification"] != "no_sgtm_detected" for r in rows),
            "sgtm_ip_mismatch_of_sgtm",
        ),
        (
            "sGTM subdomain IP mismatch (of subdomains)",
            sum(r["sgtm_classification"] == "subdomain_ip_mismatch_7d_cap" for r in rows),
            sum(r["sgtm_classification"] in ("subdomain_ip_match", "subdomain_ip_mismatch_7d_cap") for r in rows),
            "sgtm_ip_mismatch_of_subdomain",
        ),
        (
            "GCLID verified redirect stripping",
            sum(r["gclid_genuine_redirect_loss"] == "1" for r in rows),
            n,
            "gclid_genuine_stripping",
        ),
        (
            "Mobile combined banner flag (390 px)",
            sum(r["mobile_h1_occluded"] == "1" for r in rows),
            n,
            "mobile_h1_occluded",
        ),
        ("Valid /llms.txt present", sum(r["llms_txt_present"] == "1" for r in rows), n, "llms_txt_total"),
        (
            "/llms.txt Shopify default template",
            sum(r["llms_txt_origin"] == "shopify_agent_instructions" for r in rows),
            n,
            "llms_txt_shopify_default",
        ),
        ("GPTBot disallowed in robots.txt", sum(r["gptbot_robots_blocked"] == "1" for r in rows), n, "gptbot_blocked"),
        ("ClaudeBot disallowed in robots.txt", sum(r["claudebot_robots_blocked"] == "1" for r in rows), n, "claudebot_blocked"),
        ("OAI-SearchBot disallowed in robots.txt", sum(r["oai_searchbot_robots_blocked"] == "1" for r in rows), n, "oai_searchbot_blocked"),
        ("Raw HTML missing <h1>", sum(r["raw_html_h1_missing"] == "1" for r in rows), n, None),
    ]

    print(f"Dataset: {csv_path.name} (n = {n})")
    print("=" * 88)
    print(f"{'Metric':<45} {'k/N':>10} {'Pct':>7} {'95% Wilson CI':>16} {'JSON':>6}")
    print("-" * 88)

    mismatches = 0
    for label, k, denom, json_key in checks:
        pct, lo, hi = wilson_ci(k, denom)
        status = "-"
        if json_key is not None:
            ref = overall[json_key]
            ok = (
                ref["k"] == k
                and ref["n"] == denom
                and abs(ref["pct"] - pct) <= 0.11
                and abs(ref["ci_low"] - lo) <= 0.11
                and abs(ref["ci_high"] - hi) <= 0.11
            )
            status = "MATCH" if ok else "DIFF"
            if not ok:
                mismatches += 1
        print(f"{label:<45} {f'{k}/{denom}':>10} {pct:>6.1f}% [{lo:4.1f}%, {hi:5.1f}%] {status:>6}")

    # Mutually exclusive cold-load tiers
    tiers = Counter(r["cold_tier_exclusive"] for r in rows)
    print("\nMutually Exclusive Cold-Load Tiers (sum = 972):")
    for key in ("tier1_tracking", "tier2_denied_ping_only", "tier3_loader_only", "none"):
        k = tiers[key]
        pct, lo, hi = wilson_ci(k, n)
        print(f"  {key:<26} {k:>3}/972 = {pct:5.1f}% (95% CI {lo:.1f}-{hi:.1f}%)")

    # Composite risk counts (5 core flags)
    risk5 = Counter(int(r["risk_count_5_core"]) for r in rows)
    at_least_1 = sum(v for flags, v in risk5.items() if flags >= 1)
    at_least_2 = sum(v for flags, v in risk5.items() if flags >= 2)
    ref_comp = agg["compound_risk_distribution_5_core_flags"]
    assert at_least_1 == ref_comp["at_least_1_k"], "at_least_1 mismatch"
    assert at_least_2 == ref_comp["at_least_2_k"], "at_least_2 mismatch"
    print(f"\nCompound Risk (5 core flags): >=1 flag = {at_least_1}/972 ({at_least_1/n*100:.1f}%), >=2 flags = {at_least_2}/972 ({at_least_2/n*100:.1f}%) [MATCH]")

    # Pairwise Spearman correlations across the 4 pillar scores
    pillars = {
        "tracking": [float(r["pillar_1_tracking_score"]) for r in rows],
        "consent": [float(r["pillar_2_consent_score"]) for r in rows],
        "mobile": [float(r["pillar_3_mobile_score"]) for r in rows],
        "ai": [float(r["pillar_4_ai_score"]) for r in rows],
    }
    pairs = [
        ("tracking", "consent"),
        ("tracking", "mobile"),
        ("tracking", "ai"),
        ("consent", "mobile"),
        ("consent", "ai"),
        ("mobile", "ai"),
    ]
    ref_pairs = agg["pillar_spearman_matrix_n972"]["pairs"]
    print("\nFour-Pillar Pairwise Spearman Rank Correlations (n = 972):")
    for a, b in pairs:
        rho = spearman_rho(pillars[a], pillars[b])
        ref_rho = ref_pairs[f"{a}_vs_{b}"]["rho"]
        ok = abs(round(rho, 3) - ref_rho) <= 0.002
        if not ok:
            mismatches += 1
        print(f"  {a:<8} vs {b:<8} rho = {rho:+.3f} (JSON: {ref_rho:+.3f}) [{'MATCH' if ok else 'DIFF'}]")

    # Coarsened INP band vs tag vendor count Spearman correlation (codebook Section 5: +0.296)
    inp_order = {"le_100": 1, "101_150": 2, "151_200": 3, "201_300": 4, "301_500": 5, "gt_500": 6}
    inp_rows = [(int(r["tag_provider_count"]), inp_order[r["crux_mobile_inp_band"]]) for r in rows if r["crux_mobile_inp_band"] in inp_order]
    inp_rho = spearman_rho([x for x, _ in inp_rows], [y for _, y in inp_rows])
    print(f"\nTag vendors vs. coarsened CrUX Mobile INP band (n = {len(inp_rows)}): rho = {inp_rho:+.3f} (Codebook ref: +0.296)")

    # Mobile raw banner coverage median (mobile_banner_visible = 1)
    cov_vals = [float(r["mobile_banner_coverage_pct"]) for r in rows if r["mobile_banner_visible"] == "1"]
    print(f"Visible mobile banner raw coverage median (n = {len(cov_vals)}): {statistics.median(cov_vals):.1f}% (Codebook ref: 67.9%)")

    print("=" * 88)
    if mismatches == 0:
        print("ALL VERIFICATION CHECKS PASSED.")
        return 0
    print(f"VERIFICATION FAILED: {mismatches} mismatches found.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
