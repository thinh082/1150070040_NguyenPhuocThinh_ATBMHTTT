"""Tao bieu do thong ke do phan giai cao (95% Bootstrap CI Forest Plot & Boxplot theo luot)
bang Pillow tu stats_summary.json de chen vao PowerPoint.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_PHAN_TICH = THU_MUC_GOC / "results" / "analysis_ubuntu_20261018"
THONG_KE = json.loads((THU_MUC_PHAN_TICH / "stats_summary.json").read_text(encoding="utf-8"))

CAC_PHONG_THUONG = [
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]
CAC_PHONG_DAM = [
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]


def nap_phong(kich_thuoc, dam=False):
    for p in (CAC_PHONG_DAM if dam else CAC_PHONG_THUONG):
        if Path(p).exists():
            return ImageFont.truetype(p, kich_thuoc)
    return ImageFont.load_default()


def ve_bieu_do_khoang_tin_cay():
    RONG, CAO = 2200, 1100
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    phong_tieu_de = nap_phong(38, dam=True)
    phong_phu = nap_phong(26, dam=True)
    phong_nhan = nap_phong(24)
    phong_gia_tri = nap_phong(21)

    d.text((60, 24), "Chênh lệch độ trễ trung bình kèm khoảng tin cậy 95% Bootstrap (N = 2.000)",
           fill=(20, 45, 70), font=phong_tieu_de)

    nhan_kich_thuoc = {1024: "1 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
    nhan_cap = {
        ("ml-dsa", "rsa-pss"): "ML-DSA - RSA-PSS",
        ("ml-dsa", "ecdsa"): "ML-DSA - ECDSA",
        ("rsa-pss", "ecdsa"): "RSA-PSS - ECDSA",
    }

    cac_khung = [
        ("sign", "Phép ký (Sign) — Δ ms", 410, 1060),
        ("verify", "Phép xác minh (Verify) — Δ ms", 1360, 2010),
    ]
    xmin, xmax = -2.5, 4.5

    def doi_sang_x(gia_tri, x0, x1):
        return x0 + (gia_tri - xmin) / (xmax - xmin) * (x1 - x0)

    y_dinh = 140
    cao_hang = 84
    cac_hang = [(s, p) for s in (1024, 65536, 1048576) for p in (("ml-dsa", "rsa-pss"), ("ml-dsa", "ecdsa"), ("rsa-pss", "ecdsa"))]

    # Lookup pairwise
    bang_tra = {(p["size_bytes"], p["operation"], p["alg_a"], p["alg_b"]): p for p in THONG_KE["pairwise_tests"]}

    for phep_do, tieu_de, x0, x1 in cac_khung:
        d.text(((x0 + x1) // 2 - 170, 90), tieu_de, fill=(15, 95, 65), font=phong_phu)
        # Grid lines
        for vach in (-2, -1, 0, 1, 2, 3, 4):
            tx = int(doi_sang_x(vach, x0, x1))
            mau = (180, 50, 50) if vach == 0 else (230, 235, 240)
            be_rong = 3 if vach == 0 else 2
            d.line([(tx, y_dinh - 10), (tx, y_dinh + len(cac_hang) * cao_hang)], fill=mau, width=be_rong)
            d.text((tx - 16, y_dinh + len(cac_hang) * cao_hang + 12), f"{vach:+d}" if vach != 0 else "0",
                   fill=(70, 80, 90), font=phong_gia_tri)

        # Separator between sizes
        for chi_so, (s, cap) in enumerate(cac_hang):
            cy = y_dinh + chi_so * cao_hang + cao_hang // 2
            if chi_so in (3, 6):
                d.line([(x0 - 30, y_dinh + chi_so * cao_hang), (x1 + 30, y_dinh + chi_so * cao_hang)],
                       fill=(205, 215, 225), width=2)
            if phep_do == "sign":
                nhan = f"{nhan_kich_thuoc[s]} | {nhan_cap[cap]}"
                d.text((40, cy - 14), nhan, fill=(35, 45, 55), font=phong_nhan)

            ban_ghi = bang_tra[(s, phep_do, cap[0], cap[1])]
            mx = doi_sang_x(ban_ghi["diff_ms"], x0, x1)
            lx = doi_sang_x(ban_ghi["ci95_lo"], x0, x1)
            hx = doi_sang_x(ban_ghi["ci95_hi"], x0, x1)
            co_y_nghia = ban_ghi["significant_005"]
            cot = (18, 118, 82) if co_y_nghia else (130, 140, 150)

            d.line([(lx, cy), (hx, cy)], fill=cot, width=6)
            d.line([(lx, cy - 12), (lx, cy + 12)], fill=cot, width=4)
            d.line([(hx, cy - 12), (hx, cy + 12)], fill=cot, width=4)
            r = 10
            d.ellipse([(mx - r, cy - r), (mx + r, cy + r)], fill=cot, outline=(255, 255, 255), width=2)

            chuoi_p = "p<0.001*" if ban_ghi["p_value"] < 0.001 else (f"p={ban_ghi['p_value']:.3f}*" if co_y_nghia else f"p={ban_ghi['p_value']:.2f} (ns)")
            chuoi_gia_tri = f"{ban_ghi['diff_ms']:+.2f} ms ({chuoi_p})"
            vi_tri_x = hx + 14 if hx + 220 < x1 + 160 else lx - 240
            d.text((vi_tri_x, cy - 13), chuoi_gia_tri, fill=cot, font=phong_gia_tri)

    # Legend
    ly = CAO - 72
    d.ellipse([(60, ly), (80, ly + 20)], fill=(18, 118, 82))
    d.text((92, ly - 4), "Khác biệt có ý nghĩa thống kê (p < 0.05)", fill=(30, 40, 50), font=phong_gia_tri)
    d.ellipse([(560, ly), (580, ly + 20)], fill=(130, 140, 150))
    d.text((592, ly - 4), "Không khác biệt có ý nghĩa (p ≥ 0.05, CI cắt 0)", fill=(30, 40, 50), font=phong_gia_tri)
    d.text((1200, ly - 4), "Δ < 0: Thuật toán A nhanh hơn B | Δ > 0: A chậm hơn B", fill=(90, 50, 50), font=phong_gia_tri)

    duong_dan_ra = THU_MUC_PHAN_TICH / "ci_forest_plot.png"
    anh.save(duong_dan_ra, dpi=(300, 300))
    print("Saved:", duong_dan_ra)


def ve_bieu_do_hop_theo_luot():
    RONG, CAO = 2200, 1050
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    phong_tieu_de = nap_phong(38, dam=True)
    phong_phu = nap_phong(27, dam=True)
    phong_nhan = nap_phong(23, dam=True)
    phong_gia_tri = nap_phong(21)

    d.text((60, 24), "Độ ổn định độ trễ qua 3 lượt chạy độc lập (Round 1 / 2 / 3 — mỗi hộp n = 100 mẫu)",
           fill=(20, 45, 70), font=phong_tieu_de)

    bang_tra = {(r["algorithm"], r["size_bytes"], r["operation"], r["round"]): r for r in THONG_KE["round_stats"]}
    mau_thuat_toan = {
        "rsa-pss": (37, 99, 235),
        "ecdsa": (16, 150, 100),
        "ml-dsa": (217, 119, 6),
    }
    ten_thuat_toan = {"rsa-pss": "RSA-PSS", "ecdsa": "ECDSA", "ml-dsa": "ML-DSA-44"}

    cac_khung = [
        (65536, "sign", "Ký (Sign) — File 64 KiB", 110, 1040),
        (1048576, "sign", "Ký (Sign) — File 1 MiB", 1180, 2110),
    ]
    y_nho_nhat, y_lon_nhat = 4.0, 16.0
    y0, y1 = 150, 880

    def doi_sang_y(v):
        v = max(y_nho_nhat, min(y_lon_nhat, v))
        return y1 - (v - y_nho_nhat) / (y_lon_nhat - y_nho_nhat) * (y1 - y0)

    for kich_thuoc, phep_do, tieu_de, x0, x1 in cac_khung:
        d.text(((x0 + x1) // 2 - 170, 96), tieu_de, fill=(15, 95, 65), font=phong_phu)
        # Y grid
        for vach in range(4, 17, 2):
            ty = int(doi_sang_y(vach))
            d.line([(x0, ty), (x1, ty)], fill=(232, 237, 242), width=2)
            d.text((x0 - 65, ty - 13), f"{vach} ms", fill=(70, 80, 90), font=phong_gia_tri)
        d.line([(x0, y0), (x0, y1)], fill=(120, 130, 140), width=3)
        d.line([(x0, y1), (x1, y1)], fill=(120, 130, 140), width=3)

        rong_nhom = (x1 - x0) / 3.0
        for stt_nhom, thuat_toan in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
            gx = x0 + stt_nhom * rong_nhom
            cot = mau_thuat_toan[thuat_toan]
            d.text((int(gx + rong_nhom / 2 - 55), y1 + 48), ten_thuat_toan[thuat_toan], fill=cot, font=phong_nhan)
            for stt_hang, luot in enumerate((1, 2, 3)):
                ban_ghi = bang_tra[(thuat_toan, kich_thuoc, phep_do, luot)]
                cx = gx + (stt_hang + 0.5) * (rong_nhom / 3.0)
                bw = 28
                yq1, y_trung_vi, yq3 = doi_sang_y(ban_ghi["q1_ms"]), doi_sang_y(ban_ghi["median_ms"]), doi_sang_y(ban_ghi["q3_ms"])
                gia_tri_nho_nhat, gia_tri_lon_nhat = doi_sang_y(ban_ghi["min_ms"]), doi_sang_y(ban_ghi["max_ms"])
                # Whiskers
                d.line([(cx, gia_tri_lon_nhat), (cx, yq3)], fill=cot, width=3)
                d.line([(cx, yq1), (cx, gia_tri_nho_nhat)], fill=cot, width=3)
                d.line([(cx - 12, gia_tri_lon_nhat), (cx + 12, gia_tri_lon_nhat)], fill=cot, width=3)
                d.line([(cx - 12, gia_tri_nho_nhat), (cx + 12, gia_tri_nho_nhat)], fill=cot, width=3)
                # Box
                nhat = tuple(min(255, int(c * 0.25 + 255 * 0.75)) for c in cot)
                d.rectangle([(cx - bw, yq3), (cx + bw, yq1)], fill=nhat, outline=cot, width=4)
                # Median line
                d.line([(cx - bw, y_trung_vi), (cx + bw, y_trung_vi)], fill=(20, 20, 20), width=5)
                # Round label
                d.text((int(cx - 14), y1 + 12), f"R{luot}", fill=(60, 70, 80), font=phong_gia_tri)

    d.text((110, CAO - 55), "Ghi chú: Hộp biểu diễn Q1–Q3 (IQR), đường đậm là Median, râu là Min–Max (giới hạn hiển thị ≤ 16 ms).",
           fill=(80, 90, 100), font=phong_gia_tri)

    duong_dan_ra = THU_MUC_PHAN_TICH / "round_boxplot.png"
    anh.save(duong_dan_ra, dpi=(300, 300))
    print("Saved:", duong_dan_ra)


if __name__ == "__main__":
    ve_bieu_do_khoang_tin_cay()
    ve_bieu_do_hop_theo_luot()
