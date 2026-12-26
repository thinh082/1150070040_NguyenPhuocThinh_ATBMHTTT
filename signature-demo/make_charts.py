"""Tạo biểu đồ thống kê độ phân giải cao (95% Bootstrap CI Forest Plot & Boxplot theo lượt)
bằng Pillow từ stats_summary.json để chèn vào PowerPoint.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
ANALYSIS_DIR = ROOT / "results" / "analysis_ubuntu_20261018"
STATS = json.loads((ANALYSIS_DIR / "stats_summary.json").read_text(encoding="utf-8"))

FONT_PATHS = [
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]
FONT_BOLD_PATHS = [
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]


def load_font(size, bold=False):
    for p in (FONT_BOLD_PATHS if bold else FONT_PATHS):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_forest_plot():
    W, H = 2200, 1100
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    f_title = load_font(38, bold=True)
    f_sub = load_font(26, bold=True)
    f_lbl = load_font(24)
    f_val = load_font(21)

    d.text((60, 24), "Chênh lệch độ trễ trung bình kèm khoảng tin cậy 95% Bootstrap (N = 2.000)",
           fill=(20, 45, 70), font=f_title)

    size_labels = {1024: "1 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
    pair_labels = {
        ("ml-dsa", "rsa-pss"): "ML-DSA - RSA-PSS",
        ("ml-dsa", "ecdsa"): "ML-DSA - ECDSA",
        ("rsa-pss", "ecdsa"): "RSA-PSS - ECDSA",
    }

    panels = [
        ("sign", "Phép ký (Sign) — Δ ms", 410, 1060),
        ("verify", "Phép xác minh (Verify) — Δ ms", 1360, 2010),
    ]
    xmin, xmax = -2.5, 4.5

    def x_map(val, x0, x1):
        return x0 + (val - xmin) / (xmax - xmin) * (x1 - x0)

    y_top = 140
    row_h = 84
    rows = [(s, p) for s in (1024, 65536, 1048576) for p in (("ml-dsa", "rsa-pss"), ("ml-dsa", "ecdsa"), ("rsa-pss", "ecdsa"))]

    # Lookup pairwise
    lookup = {(p["size_bytes"], p["operation"], p["alg_a"], p["alg_b"]): p for p in STATS["pairwise_tests"]}

    for op, title, x0, x1 in panels:
        d.text(((x0 + x1) // 2 - 170, 90), title, fill=(15, 95, 65), font=f_sub)
        # Grid lines
        for tick in (-2, -1, 0, 1, 2, 3, 4):
            tx = int(x_map(tick, x0, x1))
            color = (180, 50, 50) if tick == 0 else (230, 235, 240)
            width = 3 if tick == 0 else 2
            d.line([(tx, y_top - 10), (tx, y_top + len(rows) * row_h)], fill=color, width=width)
            d.text((tx - 16, y_top + len(rows) * row_h + 12), f"{tick:+d}" if tick != 0 else "0",
                   fill=(70, 80, 90), font=f_val)

        # Separator between sizes
        for idx, (s, pair) in enumerate(rows):
            cy = y_top + idx * row_h + row_h // 2
            if idx in (3, 6):
                d.line([(x0 - 30, y_top + idx * row_h), (x1 + 30, y_top + idx * row_h)],
                       fill=(205, 215, 225), width=2)
            if op == "sign":
                lbl = f"{size_labels[s]} | {pair_labels[pair]}"
                d.text((40, cy - 14), lbl, fill=(35, 45, 55), font=f_lbl)

            rec = lookup[(s, op, pair[0], pair[1])]
            mx = x_map(rec["diff_ms"], x0, x1)
            lx = x_map(rec["ci95_lo"], x0, x1)
            hx = x_map(rec["ci95_hi"], x0, x1)
            sig = rec["significant_005"]
            col = (18, 118, 82) if sig else (130, 140, 150)

            d.line([(lx, cy), (hx, cy)], fill=col, width=6)
            d.line([(lx, cy - 12), (lx, cy + 12)], fill=col, width=4)
            d.line([(hx, cy - 12), (hx, cy + 12)], fill=col, width=4)
            r = 10
            d.ellipse([(mx - r, cy - r), (mx + r, cy + r)], fill=col, outline=(255, 255, 255), width=2)

            p_str = "p<0.001*" if rec["p_value"] < 0.001 else (f"p={rec['p_value']:.3f}*" if sig else f"p={rec['p_value']:.2f} (ns)")
            val_txt = f"{rec['diff_ms']:+.2f} ms ({p_str})"
            tx_pos = hx + 14 if hx + 220 < x1 + 160 else lx - 240
            d.text((tx_pos, cy - 13), val_txt, fill=col, font=f_val)

    # Legend
    ly = H - 72
    d.ellipse([(60, ly), (80, ly + 20)], fill=(18, 118, 82))
    d.text((92, ly - 4), "Khác biệt có ý nghĩa thống kê (p < 0.05)", fill=(30, 40, 50), font=f_val)
    d.ellipse([(560, ly), (580, ly + 20)], fill=(130, 140, 150))
    d.text((592, ly - 4), "Không khác biệt có ý nghĩa (p ≥ 0.05, CI cắt 0)", fill=(30, 40, 50), font=f_val)
    d.text((1200, ly - 4), "Δ < 0: Thuật toán A nhanh hơn B | Δ > 0: A chậm hơn B", fill=(90, 50, 50), font=f_val)

    out_path = ANALYSIS_DIR / "ci_forest_plot.png"
    img.save(out_path, dpi=(300, 300))
    print("Saved:", out_path)


def draw_round_boxplot():
    W, H = 2200, 1050
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    f_title = load_font(38, bold=True)
    f_sub = load_font(27, bold=True)
    f_lbl = load_font(23, bold=True)
    f_val = load_font(21)

    d.text((60, 24), "Độ ổn định độ trễ qua 3 lượt chạy độc lập (Round 1 / 2 / 3 — mỗi hộp n = 100 mẫu)",
           fill=(20, 45, 70), font=f_title)

    lookup = {(r["algorithm"], r["size_bytes"], r["operation"], r["round"]): r for r in STATS["round_stats"]}
    alg_colors = {
        "rsa-pss": (37, 99, 235),
        "ecdsa": (16, 150, 100),
        "ml-dsa": (217, 119, 6),
    }
    alg_names = {"rsa-pss": "RSA-PSS", "ecdsa": "ECDSA", "ml-dsa": "ML-DSA-44"}

    panels = [
        (65536, "sign", "Ký (Sign) — File 64 KiB", 110, 1040),
        (1048576, "sign", "Ký (Sign) — File 1 MiB", 1180, 2110),
    ]
    ymin, ymax = 4.0, 16.0
    y0, y1 = 150, 880

    def y_map(v):
        v = max(ymin, min(ymax, v))
        return y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)

    for size, op, title, x0, x1 in panels:
        d.text(((x0 + x1) // 2 - 170, 96), title, fill=(15, 95, 65), font=f_sub)
        # Y grid
        for tick in range(4, 17, 2):
            ty = int(y_map(tick))
            d.line([(x0, ty), (x1, ty)], fill=(232, 237, 242), width=2)
            d.text((x0 - 65, ty - 13), f"{tick} ms", fill=(70, 80, 90), font=f_val)
        d.line([(x0, y0), (x0, y1)], fill=(120, 130, 140), width=3)
        d.line([(x0, y1), (x1, y1)], fill=(120, 130, 140), width=3)

        group_w = (x1 - x0) / 3.0
        for g_idx, alg in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
            gx = x0 + g_idx * group_w
            col = alg_colors[alg]
            d.text((int(gx + group_w / 2 - 55), y1 + 48), alg_names[alg], fill=col, font=f_lbl)
            for r_idx, rnd in enumerate((1, 2, 3)):
                rec = lookup[(alg, size, op, rnd)]
                cx = gx + (r_idx + 0.5) * (group_w / 3.0)
                bw = 28
                yq1, ymed, yq3 = y_map(rec["q1_ms"]), y_map(rec["median_ms"]), y_map(rec["q3_ms"])
                ymin_v, ymax_v = y_map(rec["min_ms"]), y_map(rec["max_ms"])
                # Whiskers
                d.line([(cx, ymax_v), (cx, yq3)], fill=col, width=3)
                d.line([(cx, yq1), (cx, ymin_v)], fill=col, width=3)
                d.line([(cx - 12, ymax_v), (cx + 12, ymax_v)], fill=col, width=3)
                d.line([(cx - 12, ymin_v), (cx + 12, ymin_v)], fill=col, width=3)
                # Box
                light = tuple(min(255, int(c * 0.25 + 255 * 0.75)) for c in col)
                d.rectangle([(cx - bw, yq3), (cx + bw, yq1)], fill=light, outline=col, width=4)
                # Median line
                d.line([(cx - bw, ymed), (cx + bw, ymed)], fill=(20, 20, 20), width=5)
                # Round label
                d.text((int(cx - 14), y1 + 12), f"R{rnd}", fill=(60, 70, 80), font=f_val)

    d.text((110, H - 55), "Ghi chú: Hộp biểu diễn Q1–Q3 (IQR), đường đậm là Median, râu là Min–Max (giới hạn hiển thị ≤ 16 ms).",
           fill=(80, 90, 100), font=f_val)

    out_path = ANALYSIS_DIR / "round_boxplot.png"
    img.save(out_path, dpi=(300, 300))
    print("Saved:", out_path)


if __name__ == "__main__":
    draw_forest_plot()
    draw_round_boxplot()
