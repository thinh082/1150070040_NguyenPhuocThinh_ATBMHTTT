"""Phan tich thong ke (95% Bootstrap CI, kiem dinh p-value, do on dinh theo luot)
tu du lieu raw.csv cua benchmark RSA-PSS, ECDSA va ML-DSA.

Chay: python analyze_results.py
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

THU_MUC_GOC = Path(__file__).resolve().parent
FILE_THO = THU_MUC_GOC / "results/ubuntu-20261018/benchmark/20261018T045835_931302Z/raw.csv"
THU_MUC_RA = THU_MUC_GOC / "results" / "analysis_ubuntu_20261018"

CAC_THUAT_TOAN = ["rsa-pss", "ecdsa", "ml-dsa"]
CAC_KICH_THUOC = [1024, 65536, 1048576]
CAC_PHEP_DO = ["sign", "verify"]
SO_BOOTSTRAP = 2000
SO_HOAN_VI = 5000
HAT_GIONG = 2026


def so_sanh_cap(mau_a, mau_b, ngau_nhien):
    """Bootstrap 95% CI cho hieu (mean_a - mean_b) va p-value hai phia (hoan vi)."""
    a, b = np.asarray(mau_a, dtype=float), np.asarray(mau_b, dtype=float)
    hieu = float(a.mean() - b.mean())
    chi_so_a = ngau_nhien.integers(0, len(a), size=(SO_BOOTSTRAP, len(a)))
    chi_so_b = ngau_nhien.integers(0, len(b), size=(SO_BOOTSTRAP, len(b)))
    can_duoi, can_tren = np.percentile(a[chi_so_a].mean(axis=1) - b[chi_so_b].mean(axis=1), [2.5, 97.5])
    gop = np.concatenate([a, b])
    so_vuot = 0
    for _ in range(SO_HOAN_VI):
        hoan_vi = ngau_nhien.permutation(gop)
        if abs(hoan_vi[:len(a)].mean() - hoan_vi[len(a):].mean()) >= abs(hieu):
            so_vuot += 1
    return hieu, float(can_duoi), float(can_tren), (so_vuot + 1) / (SO_HOAN_VI + 1)


def chinh():
    ngau_nhien = np.random.default_rng(HAT_GIONG)
    theo_o, theo_luot, byte_chu_ky = defaultdict(list), defaultdict(list), defaultdict(list)
    with FILE_THO.open(encoding="utf-8", newline="") as luong:
        for dong in csv.DictReader(luong):
            o = (dong["algorithm"], int(dong["document_bytes"]), dong["operation"])
            do_tre = float(dong["latency_ms"])
            theo_o[o].append(do_tre)
            theo_luot[(*o, int(dong["round"]))].append(do_tre)
            if dong["operation"] == "sign":
                byte_chu_ky[dong["algorithm"]].append(int(dong["signature_bytes"]))

    # Thu tu cac vong lap quyet dinh day so ngau nhien, khong doi de tai lap ket qua.
    cac_o = [(thuat_toan, so_byte, phep_do) for thuat_toan in CAC_THUAT_TOAN
             for so_byte in CAC_KICH_THUOC for phep_do in CAC_PHEP_DO]
    bang_tom_tat = []
    for o in cac_o:
        mau = np.asarray(theo_o[o], dtype=float)
        chi_so = ngau_nhien.integers(0, len(mau), size=(SO_BOOTSTRAP, len(mau)))
        can_duoi, can_tren = np.percentile(mau[chi_so].mean(axis=1), [2.5, 97.5])
        q1, trung_vi, q3, p95 = np.percentile(mau, [25, 50, 75, 95])
        bang_tom_tat.append({
            "algorithm": o[0], "size_bytes": o[1], "operation": o[2], "n": len(mau),
            "mean_ms": round(float(mau.mean()), 3),
            "ci95_lo": round(float(can_duoi), 3), "ci95_hi": round(float(can_tren), 3),
            "median_ms": round(float(trung_vi), 3), "sd_ms": round(float(np.std(mau, ddof=1)), 3),
            "iqr_ms": round(float(q3 - q1), 3), "p95_ms": round(float(p95), 3),
            "min_ms": round(float(mau.min()), 3), "max_ms": round(float(mau.max()), 3),
        })

    bang_so_sanh = []
    for so_byte in CAC_KICH_THUOC:
        for phep_do in CAC_PHEP_DO:
            for a, b in (("ml-dsa", "rsa-pss"), ("ml-dsa", "ecdsa"), ("rsa-pss", "ecdsa")):
                hieu, can_duoi, can_tren, p = so_sanh_cap(
                    theo_o[a, so_byte, phep_do], theo_o[b, so_byte, phep_do], ngau_nhien)
                bang_so_sanh.append({
                    "size_bytes": so_byte, "operation": phep_do, "alg_a": a, "alg_b": b,
                    "diff_ms": round(hieu, 3), "ci95_lo": round(can_duoi, 3), "ci95_hi": round(can_tren, 3),
                    "p_value": round(p, 5), "significant_005": p < 0.05,
                })

    bang_theo_luot = []
    for o in cac_o:
        for luot in (1, 2, 3):
            mau = np.asarray(theo_luot[(*o, luot)], dtype=float)
            q1, trung_vi, q3 = np.percentile(mau, [25, 50, 75])
            bang_theo_luot.append({
                "algorithm": o[0], "size_bytes": o[1], "operation": o[2], "round": luot,
                "mean_ms": round(float(mau.mean()), 3), "median_ms": round(float(trung_vi), 3),
                "q1_ms": round(float(q1), 3), "q3_ms": round(float(q3), 3),
                "min_ms": round(float(mau.min()), 3), "max_ms": round(float(mau.max()), 3),
            })

    bang_chu_ky = {ten: {"min_bytes": min(byte_chu_ky[ten]), "max_bytes": max(byte_chu_ky[ten]),
                         "mean_bytes": round(float(np.mean(byte_chu_ky[ten])), 2)} for ten in CAC_THUAT_TOAN}
    THU_MUC_RA.mkdir(parents=True, exist_ok=True)
    (THU_MUC_RA / "stats_summary.json").write_text(json.dumps({
        "source": str(FILE_THO), "n_bootstrap": SO_BOOTSTRAP, "seed": HAT_GIONG,
        "signature_bytes": bang_chu_ky, "summary_cells": bang_tom_tat,
        "pairwise_tests": bang_so_sanh, "round_stats": bang_theo_luot,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== KICH THUOC CHU KY (bytes) ===")
    for ten, muc in bang_chu_ky.items():
        print(f"  {ten:8s}: min={muc['min_bytes']}, max={muc['max_bytes']}, mean={muc['mean_bytes']}")
    print("\n=== TOM TAT TUNG O (95% Bootstrap CI) ===")
    for muc in bang_tom_tat:
        print(f"  {muc['algorithm']:8s} | {muc['size_bytes']:7d}B | {muc['operation']:6s} | n={muc['n']} | "
              f"mean={muc['mean_ms']:6.3f} [{muc['ci95_lo']:6.3f}, {muc['ci95_hi']:6.3f}] | "
              f"med={muc['median_ms']:6.3f} | p95={muc['p95_ms']:6.3f} | sd={muc['sd_ms']:5.3f}")
    print("\n=== SO SANH TUNG CAP (hieu = A - B, ms) ===")
    for muc in bang_so_sanh:
        dau = "*" if muc["significant_005"] else "ns"
        print(f"  {muc['size_bytes']:7d}B | {muc['operation']:6s} | {muc['alg_a']:7s} - {muc['alg_b']:7s} = "
              f"{muc['diff_ms']:+7.3f} ms [{muc['ci95_lo']:+7.3f}, {muc['ci95_hi']:+7.3f}] | "
              f"p={muc['p_value']:.5f} ({dau})")


if __name__ == "__main__":
    chinh()
