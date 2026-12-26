"""Tạo 6 hình minh họa học thuật (300 DPI, Times New Roman, dấu phẩy thập phân tiếng Việt)
cho Báo cáo tiểu luận cuối môn — không sửa bất kỳ file nào trong signature-demo/.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
STATS_PATH = ROOT / "signature-demo" / "results" / "analysis_ubuntu_20261018" / "stats_summary.json"
STATS = json.loads(STATS_PATH.read_text(encoding="utf-8"))
FIG_DIR = ROOT / "output" / "report" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\times.ttf"
FONT_BOLD = r"C:\Windows\Fonts\timesbd.ttf"


def fnt(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def vn(val, dec=2):
    return f"{val:.{dec}f}".replace(".", ",")


def draw_centered_text(d, box, text, font, fill=(0, 0, 0), line_gap=6):
    x0, y0, x1, y1 = box
    lines = text.split("\n")
    heights = [d.textbbox((0, 0), ln, font=font)[3] for ln in lines]
    total_h = sum(heights) + line_gap * (len(lines) - 1)
    cy = y0 + (y1 - y0 - total_h) / 2
    for ln, h in zip(lines, heights):
        w = d.textlength(ln, font=font)
        d.text((x0 + (x1 - x0 - w) / 2, cy), ln, font=font, fill=fill)
        cy += h + line_gap


def draw_arrow_right(d, x0, x1, y, color=(20, 20, 20)):
    d.line([(x0, y), (x1 - 12, y)], fill=color, width=3)
    d.polygon([(x1, y), (x1 - 16, y - 9), (x1 - 16, y + 9)], fill=color)


def make_fig_3_1():
    """Hình 3.1. Quy trình nghiên cứu tổng quát."""
    W, H = 2000, 560
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    steps = [
        ("Giai đoạn 1\nChuẩn bị dữ liệu", "Bộ vector NIST FIPS 204\n(45 mẫu thuần, SHA-256)\nTập tài liệu 1 KiB, 64 KiB, 1 MiB"),
        ("Giai đoạn 2\nKiểm thử độ đúng", "24 tình huống đúng và lỗi\n45 vector chuẩn NIST\nGhi nhận 0 sai sót"),
        ("Giai đoạn 3\nĐo hiệu năng", "Ubuntu 24.04 / OpenSSL 3.5.9\n3 lượt x 100 lần (5.400 mẫu)\nTrộn thứ tự, giữ mọi mẫu"),
        ("Giai đoạn 4\nPhân tích thống kê", "Mean, Median, P95\nBootstrap 95% CI (2.000 lần)\nPermutation + hiệu chỉnh Holm"),
    ]
    bw, bh = 410, 320
    gap = 75
    start_x = (W - (4 * bw + 3 * gap)) // 2
    y0 = 120

    for i, (head, body) in enumerate(steps):
        x = start_x + i * (bw + gap)
        # Header box
        d.rectangle([(x, y0), (x + bw, y0 + 100)], fill=(235, 240, 246), outline=(25, 45, 75), width=3)
        draw_centered_text(d, (x + 10, y0 + 8, x + bw - 10, y0 + 92), head, fnt(28, True), (15, 35, 65))
        # Body box
        d.rectangle([(x, y0 + 100), (x + bw, y0 + bh)], fill=(255, 255, 255), outline=(25, 45, 75), width=3)
        draw_centered_text(d, (x + 14, y0 + 112, x + bw - 14, y0 + bh - 12), body, fnt(23, False), (25, 25, 25), line_gap=10)
        if i < 3:
            draw_arrow_right(d, x + bw + 8, x + bw + gap - 8, y0 + bh // 2, (25, 45, 75))

    draw_centered_text(d, (0, 26, W, 86), "Quy trình thực nghiệm so sánh RSA-PSS, ECDSA và ML-DSA", fnt(34, True), (0, 0, 0))
    img.save(FIG_DIR / "hinh_3_1_quy_trinh_nghien_cuu.png", dpi=(300, 300))


def make_fig_3_2():
    """Hình 3.2. Luồng nghiệp vụ ký số, xác minh và chuyển đổi linh hoạt thuật toán."""
    W, H = 2000, 560
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    boxes = [
        "1. Yêu cầu thao tác\nSinh khóa / Ký /\nXác minh tài liệu",
        "2. Lớp chọn thuật toán\nRSA-3072 PSS\nECDSA P-256\nML-DSA-44",
        "3. Kiểm tra đầu vào\nTồn tại tệp, tính tương\nthích khóa và cấu hình",
        "4. Thực thi mật mã\nThư viện chuẩn\nOpenSSL 3.5.9",
        "5. Đầu ra và nhật ký\nTệp chữ ký tách rời\nKết quả Hợp lệ / Từ chối",
    ]
    bw, bh = 335, 260
    gap = 55
    start_x = (W - (5 * bw + 4 * gap)) // 2
    y0 = 150

    for i, text in enumerate(boxes):
        x = start_x + i * (bw + gap)
        fill = (242, 246, 250) if i == 1 else (255, 255, 255)
        d.rectangle([(x, y0), (x + bw, y0 + bh)], fill=fill, outline=(0, 0, 0), width=3)
        draw_centered_text(d, (x + 12, y0 + 12, x + bw - 12, y0 + bh - 12), text, fnt(23, i == 1), (0, 0, 0), line_gap=8)
        if i < 4:
            draw_arrow_right(d, x + bw + 6, x + bw + gap - 6, y0 + bh // 2, (0, 0, 0))

    draw_centered_text(d, (0, 32, W, 92), "Luồng nghiệp vụ ký số tài liệu theo kiến trúc linh hoạt mật mã", fnt(34, True), (0, 0, 0))
    draw_centered_text(d, (0, 450, W, 520), "Cấu hình từng thuật toán được khóa cố định, không tự động chuyển đổi hoặc hạ cấp khi gặp lỗi.", fnt(24, False), (60, 60, 60))
    img.save(FIG_DIR / "hinh_3_2_luong_ky_xac_minh.png", dpi=(300, 300))


def make_fig_4_1():
    """Hình 4.1. Độ trễ trung bình kèm khoảng tin cậy 95% theo cỡ tài liệu (Ký và Xác minh)."""
    W, H = 2200, 1050
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    cell_map = {(c["algorithm"], c["size_bytes"], c["operation"]): c for c in STATS["summary_cells"]}
    colors = {
        "rsa-pss": (47, 85, 151),
        "ecdsa": (84, 130, 53),
        "ml-dsa": (197, 90, 17),
    }
    names = {"rsa-pss": "RSA-3072 PSS", "ecdsa": "ECDSA P-256", "ml-dsa": "ML-DSA-44"}
    sizes = [(1024, "1 KiB"), (65536, "64 KiB"), (1048576, "1 MiB")]

    draw_centered_text(d, (0, 20, W, 76), "Độ trễ trung bình kèm khoảng tin cậy 95% theo kích thước tài liệu (n = 300 mẫu mỗi cột)", fnt(34, True))

    panels = [
        ("sign", "Phép ký (Sign)", 130, 1040, 13.0),
        ("verify", "Phép xác minh (Verify)", 1200, 2110, 13.0),
    ]
    y0, y1 = 150, 860

    for op, ptitle, x0, x1, ymax in panels:
        draw_centered_text(d, (x0, 92, x1, 136), ptitle, fnt(28, True), (20, 45, 75))
        for tick in range(0, 14, 2):
            ty = int(y1 - tick / ymax * (y1 - y0))
            d.line([(x0, ty), (x1, ty)], fill=(230, 234, 238), width=2)
            lbl = f"{tick}"
            w = d.textlength(lbl, font=fnt(22))
            d.text((x0 - w - 14, ty - 13), lbl, fill=(40, 40, 40), font=fnt(22))
        d.line([(x0, y0), (x0, y1)], fill=(40, 40, 40), width=3)
        d.line([(x0, y1), (x1, y1)], fill=(40, 40, 40), width=3)
        d.text((x0 - 85, y0 - 38), "ms", fill=(40, 40, 40), font=fnt(23, True))

        grp_w = (x1 - x0) / 3.0
        bar_w = 68
        for gi, (sz, slbl) in enumerate(sizes):
            gx = x0 + gi * grp_w
            draw_centered_text(d, (gx, y1 + 14, gx + grp_w, y1 + 52), slbl, fnt(25, True))
            start_b = gx + (grp_w - 3 * bar_w - 2 * 14) / 2
            for ai, alg in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
                c = cell_map[(alg, sz, op)]
                bx = start_b + ai * (bar_w + 14)
                by = y1 - c["mean_ms"] / ymax * (y1 - y0)
                d.rectangle([(bx, by), (bx + bar_w, y1)], fill=colors[alg], outline=(30, 30, 30), width=1)
                # 95% CI error bar
                ylo = y1 - c["ci95_lo"] / ymax * (y1 - y0)
                yhi = y1 - c["ci95_hi"] / ymax * (y1 - y0)
                cx = bx + bar_w / 2
                d.line([(cx, yhi), (cx, ylo)], fill=(0, 0, 0), width=3)
                d.line([(cx - 8, yhi), (cx + 8, yhi)], fill=(0, 0, 0), width=3)
                d.line([(cx - 8, ylo), (cx + 8, ylo)], fill=(0, 0, 0), width=3)
                # Data label
                vtxt = vn(c["mean_ms"], 2)
                vw = d.textlength(vtxt, font=fnt(20, True))
                d.text((cx - vw / 2, yhi - 28), vtxt, fill=(10, 10, 10), font=fnt(20, True))

    # Legend
    lx = 640
    ly = 955
    for alg in ("rsa-pss", "ecdsa", "ml-dsa"):
        d.rectangle([(lx, ly), (lx + 32, ly + 24)], fill=colors[alg], outline=(30, 30, 30))
        d.text((lx + 44, ly - 3), names[alg], fill=(0, 0, 0), font=fnt(25, True))
        lx += 330

    img.save(FIG_DIR / "hinh_4_1_do_tre_ky_xac_minh.png", dpi=(300, 300))


def make_fig_4_2():
    """Hình 4.2. Kích thước khóa (DER) và chữ ký theo thuật toán (biểu đồ cột ngang)."""
    W, H = 2000, 880
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    draw_centered_text(d, (0, 22, W, 76), "So sánh kích thước khóa (định dạng DER) và chữ ký (đơn vị: byte)", fnt(34, True))

    categories = [
        ("Khóa riêng (DER)", {"rsa-pss": 1767, "ecdsa": 121, "ml-dsa": 2626}),
        ("Khóa công khai (SPKI DER)", {"rsa-pss": 422, "ecdsa": 91, "ml-dsa": 1334}),
        ("Chữ ký (Signature)", {"rsa-pss": 384, "ecdsa": 71, "ml-dsa": 2420}),
    ]
    colors = {"rsa-pss": (47, 85, 151), "ecdsa": (84, 130, 53), "ml-dsa": (197, 90, 17)}
    names = {"rsa-pss": "RSA-3072 PSS", "ecdsa": "ECDSA P-256", "ml-dsa": "ML-DSA-44"}

    x0, x1 = 430, 1860
    y0, y1 = 120, 740
    xmax = 3000.0

    for tick in range(0, 3001, 500):
        tx = int(x0 + tick / xmax * (x1 - x0))
        d.line([(tx, y0), (tx, y1)], fill=(230, 234, 238), width=2)
        tlbl = f"{tick:,}".replace(",", ".")
        tw = d.textlength(tlbl, font=fnt(22))
        d.text((tx - tw / 2, y1 + 12), tlbl, fill=(40, 40, 40), font=fnt(22))
    d.line([(x0, y0), (x0, y1)], fill=(40, 40, 40), width=3)
    d.line([(x0, y1), (x1, y1)], fill=(40, 40, 40), width=3)

    grp_h = (y1 - y0) / 3.0
    bar_h = 44
    for gi, (clbl, vals) in enumerate(categories):
        gy = y0 + gi * grp_h
        draw_centered_text(d, (20, gy, x0 - 20, gy + grp_h), clbl, fnt(25, True))
        start_y = gy + (grp_h - 3 * bar_h - 2 * 12) / 2
        for ai, alg in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
            v = vals[alg]
            by = start_y + ai * (bar_h + 12)
            bx = x0 + v / xmax * (x1 - x0)
            d.rectangle([(x0, by), (bx, by + bar_h)], fill=colors[alg], outline=(30, 30, 30), width=1)
            vstr = "70–72 B (TB 71)" if (clbl.startswith("Chữ ký") and alg == "ecdsa") else f"{v:,} B".replace(",", ".")
            d.text((bx + 12, by + 8), vstr, fill=(10, 10, 10), font=fnt(22, True))

    lx, ly = 540, 805
    for alg in ("rsa-pss", "ecdsa", "ml-dsa"):
        d.rectangle([(lx, ly), (lx + 32, ly + 24)], fill=colors[alg], outline=(30, 30, 30))
        d.text((lx + 44, ly - 3), names[alg], fill=(0, 0, 0), font=fnt(25, True))
        lx += 330

    img.save(FIG_DIR / "hinh_4_2_kich_thuoc_khoa_chu_ky.png", dpi=(300, 300))


def make_fig_4_3():
    """Hình 4.3. Chênh lệch độ trễ trung bình kèm 95% CI và p-value hiệu chỉnh Holm."""
    pw = STATS["pairwise_tests"]
    m = len(pw)
    indexed = sorted(enumerate(pw), key=lambda x: x[1]["p_value"])
    holm = [0.0] * m
    rmax = 0.0
    for rank, (oi, rec) in enumerate(indexed):
        rmax = max(rmax, min(1.0, rec["p_value"] * (m - rank)))
        holm[oi] = rmax

    lookup = {}
    for i, rec in enumerate(pw):
        rec2 = dict(rec)
        rec2["p_holm"] = holm[i]
        lookup[(rec["size_bytes"], rec["operation"], rec["alg_a"], rec["alg_b"])] = rec2

    W, H = 2200, 1120
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    draw_centered_text(d, (0, 20, W, 74), "Chênh lệch độ trễ trung bình kèm khoảng tin cậy 95% và p-value hiệu chỉnh Holm", fnt(34, True))

    size_labels = {1024: "1 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
    pair_labels = {
        ("ml-dsa", "rsa-pss"): "ML-DSA trừ RSA-PSS",
        ("ml-dsa", "ecdsa"): "ML-DSA trừ ECDSA",
        ("rsa-pss", "ecdsa"): "RSA-PSS trừ ECDSA",
    }
    panels = [
        ("sign", "Phép ký (ms)", 430, 1080),
        ("verify", "Phép xác minh (ms)", 1350, 2000),
    ]
    xmin, xmax = -2.5, 4.5
    y_top, row_h = 148, 86
    rows = [(s, p) for s in (1024, 65536, 1048576) for p in (("ml-dsa", "rsa-pss"), ("ml-dsa", "ecdsa"), ("rsa-pss", "ecdsa"))]

    def x_map(val, x0, x1):
        return x0 + (val - xmin) / (xmax - xmin) * (x1 - x0)

    for op, ptitle, x0, x1 in panels:
        draw_centered_text(d, (x0, 88, x1, 132), ptitle, fnt(27, True), (20, 45, 75))
        for tick in (-2, -1, 0, 1, 2, 3, 4):
            tx = int(x_map(tick, x0, x1))
            col = (180, 40, 40) if tick == 0 else (230, 234, 238)
            d.line([(tx, y_top - 8), (tx, y_top + len(rows) * row_h)], fill=col, width=3 if tick == 0 else 2)
            tlbl = f"{tick:+d}" if tick != 0 else "0"
            d.text((tx - 14, y_top + len(rows) * row_h + 10), tlbl, fill=(50, 50, 50), font=fnt(21))

        for idx, (s, pair) in enumerate(rows):
            cy = y_top + idx * row_h + row_h // 2
            if idx in (3, 6):
                d.line([(x0 - 25, y_top + idx * row_h), (x1 + 25, y_top + idx * row_h)], fill=(200, 208, 216), width=2)
            if op == "sign":
                d.text((35, cy - 14), f"{size_labels[s]} | {pair_labels[pair]}", fill=(20, 20, 20), font=fnt(23))
            rec = lookup[(s, op, pair[0], pair[1])]
            mx = x_map(rec["diff_ms"], x0, x1)
            lx = x_map(rec["ci95_lo"], x0, x1)
            hx = x_map(rec["ci95_hi"], x0, x1)
            sig = rec["p_holm"] < 0.05
            col = (24, 110, 72) if sig else (120, 128, 136)

            d.line([(lx, cy), (hx, cy)], fill=col, width=6)
            d.line([(lx, cy - 11), (lx, cy + 11)], fill=col, width=4)
            d.line([(hx, cy - 11), (hx, cy + 11)], fill=col, width=4)
            d.ellipse([(mx - 9, cy - 9), (mx + 9, cy + 9)], fill=col, outline=(255, 255, 255), width=2)

            p_str = f"p={vn(rec['p_holm'], 3)}*" if sig else f"p={vn(rec['p_holm'], 3)} (ns)"
            val_txt = f"{'+' if rec['diff_ms'] >= 0 else ''}{vn(rec['diff_ms'], 2)} ({p_str})"
            tx_pos = hx + 12 if hx + 240 < x1 + 185 else lx - 245
            d.text((tx_pos, cy - 13), val_txt, fill=col, font=fnt(20, sig))

    ly = H - 72
    d.ellipse([(60, ly), (80, ly + 20)], fill=(24, 110, 72))
    d.text((92, ly - 4), "Có ý nghĩa sau hiệu chỉnh Holm (p < 0,05): 12/18 cặp", fill=(20, 20, 20), font=fnt(23))
    d.ellipse([(760, ly), (780, ly + 20)], fill=(120, 128, 136))
    d.text((792, ly - 4), "Chưa phát hiện khác biệt (p ≥ 0,05): 6/18 cặp", fill=(20, 20, 20), font=fnt(23))

    img.save(FIG_DIR / "hinh_4_3_kiem_dinh_holm_ci.png", dpi=(300, 300))


def make_fig_4_4():
    """Hình 4.4. Phân bố độ trễ ký qua 3 lượt chạy độc lập (không cắt trục tung)."""
    W, H = 2200, 1060
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    draw_centered_text(d, (0, 20, W, 74), "Phân bố độ trễ phép ký qua 3 lượt chạy độc lập (Lượt 1, Lượt 2, Lượt 3; mỗi hộp n = 100)", fnt(33, True))

    lookup = {(r["algorithm"], r["size_bytes"], r["operation"], r["round"]): r for r in STATS["round_stats"]}
    colors = {"rsa-pss": (47, 85, 151), "ecdsa": (84, 130, 53), "ml-dsa": (197, 90, 17)}
    names = {"rsa-pss": "RSA-PSS", "ecdsa": "ECDSA", "ml-dsa": "ML-DSA-44"}

    # Full unclipped y-range (up to 20 ms since max observed is 18.404 ms)
    ymin, ymax = 4.0, 20.0
    y0, y1 = 150, 880

    def y_map(v):
        return y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)

    panels = [
        (65536, "sign", "Phép ký trên tài liệu 64 KiB", 120, 1050),
        (1048576, "sign", "Phép ký trên tài liệu 1 MiB", 1190, 2120),
    ]

    for size, op, ptitle, x0, x1 in panels:
        draw_centered_text(d, (x0, 92, x1, 136), ptitle, fnt(27, True), (20, 45, 75))
        for tick in range(4, 21, 2):
            ty = int(y_map(tick))
            d.line([(x0, ty), (x1, ty)], fill=(230, 234, 238), width=2)
            d.text((x0 - 72, ty - 13), f"{tick} ms", fill=(50, 50, 50), font=fnt(21))
        d.line([(x0, y0), (x0, y1)], fill=(40, 40, 40), width=3)
        d.line([(x0, y1), (x1, y1)], fill=(40, 40, 40), width=3)

        grp_w = (x1 - x0) / 3.0
        for gi, alg in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
            gx = x0 + gi * grp_w
            col = colors[alg]
            draw_centered_text(d, (gx, y1 + 48, gx + grp_w, y1 + 88), names[alg], fnt(25, True), col)
            for ri, rnd in enumerate((1, 2, 3)):
                rec = lookup[(alg, size, op, rnd)]
                cx = gx + (ri + 0.5) * (grp_w / 3.0)
                bw = 26
                yq1, ymed, yq3 = y_map(rec["q1_ms"]), y_map(rec["median_ms"]), y_map(rec["q3_ms"])
                ymin_v, ymax_v = y_map(rec["min_ms"]), y_map(rec["max_ms"])
                d.line([(cx, ymax_v), (cx, yq3)], fill=col, width=3)
                d.line([(cx, yq1), (cx, ymin_v)], fill=col, width=3)
                d.line([(cx - 11, ymax_v), (cx + 11, ymax_v)], fill=col, width=3)
                d.line([(cx - 11, ymin_v), (cx + 11, ymin_v)], fill=col, width=3)
                light = tuple(min(255, int(c * 0.25 + 255 * 0.75)) for c in col)
                d.rectangle([(cx - bw, yq3), (cx + bw, yq1)], fill=light, outline=col, width=4)
                d.line([(cx - bw, ymed), (cx + bw, ymed)], fill=(15, 15, 15), width=5)
                d.text((int(cx - 16), y1 + 12), f"L{rnd}", fill=(40, 40, 40), font=fnt(22))

    draw_centered_text(d, (0, H - 62, W, H - 16), "Hộp biểu diễn khoảng tứ phân vị Q1 đến Q3, vạch đen là trung vị, hai đầu râu là giá trị nhỏ nhất và lớn nhất thực tế (trục tung đầy đủ đến 20 ms).", fnt(22), (60, 60, 60))
    img.save(FIG_DIR / "hinh_4_4_on_dinh_3_luot.png", dpi=(300, 300))


if __name__ == "__main__":
    make_fig_3_1()
    make_fig_3_2()
    make_fig_4_1()
    make_fig_4_2()
    make_fig_4_3()
    make_fig_4_4()
    print("Generated 6 figures in:", FIG_DIR)
