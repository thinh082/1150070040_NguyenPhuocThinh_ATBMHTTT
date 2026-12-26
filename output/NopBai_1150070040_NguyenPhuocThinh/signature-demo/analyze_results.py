"""Phân tích thống kê (95% Bootstrap CI, kiểm định p-value, độ ổn định theo lượt)
từ dữ liệu raw.csv của benchmark RSA-PSS, ECDSA và ML-DSA.

Chạy: python analyze_results.py
"""

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
BENCH_DIR = ROOT / "results" / "ubuntu-20261018" / "benchmark" / "20261018T045835_931302Z"
RAW_CSV = BENCH_DIR / "raw.csv"
OUT_DIR = ROOT / "results" / "analysis_ubuntu_20261018"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ALGS = ["rsa-pss", "ecdsa", "ml-dsa"]
SIZES = [1024, 65536, 1048576]
OPS = ["sign", "verify"]
N_BOOT = 2000
SEED = 2026


def bootstrap_ci_mean(values, rng, n_boot=N_BOOT):
    arr = np.asarray(values, dtype=float)
    n = len(arr)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(arr.mean()), float(lo), float(hi)


def bootstrap_diff_test(vals_a, vals_b, rng, n_boot=N_BOOT):
    """Bootstrap 95% CI cho hiệu (mean_a - mean_b) và p-value hai phía (permutation)."""
    a = np.asarray(vals_a, dtype=float)
    b = np.asarray(vals_b, dtype=float)
    obs_diff = float(a.mean() - b.mean())
    idx_a = rng.integers(0, len(a), size=(n_boot, len(a)))
    idx_b = rng.integers(0, len(b), size=(n_boot, len(b)))
    diffs = a[idx_a].mean(axis=1) - b[idx_b].mean(axis=1)
    lo, hi = np.percentile(diffs, [2.5, 97.5])

    # Two-sided permutation test for p-value
    combined = np.concatenate([a, b])
    na = len(a)
    n_perm = 5000
    exceed = 0
    for _ in range(n_perm):
        perm = rng.permutation(combined)
        d = perm[:na].mean() - perm[na:].mean()
        if abs(d) >= abs(obs_diff):
            exceed += 1
    p_val = (exceed + 1) / (n_perm + 1)
    return obs_diff, float(lo), float(hi), float(p_val)


def main():
    rng = np.random.default_rng(SEED)
    by_cell = defaultdict(list)
    by_round = defaultdict(list)
    sig_bytes = defaultdict(list)

    with RAW_CSV.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            alg = row["algorithm"]
            size = int(row["document_bytes"])
            op = row["operation"]
            rnd = int(row["round"])
            lat = float(row["latency_ms"])
            sb = int(row["signature_bytes"])
            by_cell[(alg, size, op)].append(lat)
            by_round[(alg, size, op, rnd)].append(lat)
            if op == "sign":
                sig_bytes[alg].append(sb)

    summary_cells = []
    for alg in ALGS:
        for size in SIZES:
            for op in OPS:
                vals = np.asarray(by_cell[(alg, size, op)], dtype=float)
                mean, ci_lo, ci_hi = bootstrap_ci_mean(vals, rng)
                med = float(np.median(vals))
                sd = float(np.std(vals, ddof=1))
                p95 = float(np.percentile(vals, 95))
                iqr = float(np.percentile(vals, 75) - np.percentile(vals, 25))
                summary_cells.append({
                    "algorithm": alg,
                    "size_bytes": size,
                    "operation": op,
                    "n": len(vals),
                    "mean_ms": round(mean, 3),
                    "ci95_lo": round(ci_lo, 3),
                    "ci95_hi": round(ci_hi, 3),
                    "median_ms": round(med, 3),
                    "sd_ms": round(sd, 3),
                    "iqr_ms": round(iqr, 3),
                    "p95_ms": round(p95, 3),
                    "min_ms": round(float(vals.min()), 3),
                    "max_ms": round(float(vals.max()), 3),
                })

    pairwise = []
    pairs = [("ml-dsa", "rsa-pss"), ("ml-dsa", "ecdsa"), ("rsa-pss", "ecdsa")]
    for size in SIZES:
        for op in OPS:
            for a, b in pairs:
                diff, lo, hi, pval = bootstrap_diff_test(
                    by_cell[(a, size, op)], by_cell[(b, size, op)], rng
                )
                pairwise.append({
                    "size_bytes": size,
                    "operation": op,
                    "alg_a": a,
                    "alg_b": b,
                    "diff_ms": round(diff, 3),
                    "ci95_lo": round(lo, 3),
                    "ci95_hi": round(hi, 3),
                    "p_value": round(pval, 5),
                    "significant_005": pval < 0.05,
                })

    round_stats = []
    for alg in ALGS:
        for size in SIZES:
            for op in OPS:
                for rnd in (1, 2, 3):
                    vals = np.asarray(by_round[(alg, size, op, rnd)], dtype=float)
                    q1, med, q3 = np.percentile(vals, [25, 50, 75])
                    round_stats.append({
                        "algorithm": alg,
                        "size_bytes": size,
                        "operation": op,
                        "round": rnd,
                        "mean_ms": round(float(vals.mean()), 3),
                        "median_ms": round(float(med), 3),
                        "q1_ms": round(float(q1), 3),
                        "q3_ms": round(float(q3), 3),
                        "min_ms": round(float(vals.min()), 3),
                        "max_ms": round(float(vals.max()), 3),
                    })

    sig_summary = {}
    for alg in ALGS:
        arr = np.asarray(sig_bytes[alg], dtype=int)
        sig_summary[alg] = {
            "min_bytes": int(arr.min()),
            "max_bytes": int(arr.max()),
            "mean_bytes": round(float(arr.mean()), 2),
        }

    out = {
        "source": str(RAW_CSV),
        "n_bootstrap": N_BOOT,
        "seed": SEED,
        "signature_bytes": sig_summary,
        "summary_cells": summary_cells,
        "pairwise_tests": pairwise,
        "round_stats": round_stats,
    }
    (OUT_DIR / "stats_summary.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("=== SIGNATURE SIZES (bytes) ===")
    for k, v in sig_summary.items():
        print(f"  {k:8s}: min={v['min_bytes']}, max={v['max_bytes']}, mean={v['mean_bytes']}")

    print("\n=== SUMMARY CELLS (n=300 each, 95% Bootstrap CI) ===")
    for c in summary_cells:
        print(
            f"  {c['algorithm']:8s} | {c['size_bytes']:7d}B | {c['operation']:6s} | "
            f"mean={c['mean_ms']:6.3f} [{c['ci95_lo']:6.3f}, {c['ci95_hi']:6.3f}] | "
            f"med={c['median_ms']:6.3f} | p95={c['p95_ms']:6.3f} | sd={c['sd_ms']:5.3f}"
        )

    print("\n=== PAIRWISE TESTS (diff = A - B, ms) ===")
    for p in pairwise:
        sig = "*" if p["significant_005"] else "ns"
        print(
            f"  {p['size_bytes']:7d}B | {p['operation']:6s} | {p['alg_a']:7s} - {p['alg_b']:7s} = "
            f"{p['diff_ms']:+7.3f} ms [{p['ci95_lo']:+7.3f}, {p['ci95_hi']:+7.3f}] | p={p['p_value']:.5f} ({sig})"
        )


if __name__ == "__main__":
    main()
