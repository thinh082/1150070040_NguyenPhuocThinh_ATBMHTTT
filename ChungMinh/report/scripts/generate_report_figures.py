"""Tao 6 hinh minh hoa hoc thuat (300 DPI, Times New Roman, dau phay thap phan tieng Viet)
cho Bao cao tieu luan cuoi mon — khong sua bat ky file nao trong SourceCode/.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

THU_MUC_GOC = Path(__file__).resolve().parents[3]
FILE_THONG_KE = THU_MUC_GOC / "SourceCode" / "results" / "analysis_ubuntu_20261018" / "stats_summary.json"
THONG_KE = json.loads(FILE_THONG_KE.read_text(encoding="utf-8"))
THU_MUC_HINH = THU_MUC_GOC / "ChungMinh" / "report" / "figures"
THU_MUC_HINH.mkdir(parents=True, exist_ok=True)

PHONG_THUONG = r"C:\Windows\Fonts\times.ttf"
PHONG_DAM = r"C:\Windows\Fonts\timesbd.ttf"


def lay_phong(kich_thuoc, dam=False):
    return ImageFont.truetype(PHONG_DAM if dam else PHONG_THUONG, kich_thuoc)


def so_kieu_viet(gia_tri, so_le=2):
    return f"{gia_tri:.{so_le}f}".replace(".", ",")


def ve_chu_giua(d, hop, van_ban, phong, to_mau=(0, 0, 0), cach_dong=6):
    x0, y0, x1, y1 = hop
    cac_dong = van_ban.split("\n")
    cac_chieu_cao = [d.textbbox((0, 0), ln, font=phong)[3] for ln in cac_dong]
    tong_cao = sum(cac_chieu_cao) + cach_dong * (len(cac_dong) - 1)
    cy = y0 + (y1 - y0 - tong_cao) / 2
    for ln, h in zip(cac_dong, cac_chieu_cao):
        w = d.textlength(ln, font=phong)
        d.text((x0 + (x1 - x0 - w) / 2, cy), ln, font=phong, fill=to_mau)
        cy += h + cach_dong


def ve_mui_ten_phai(d, x0, x1, y, mau=(20, 20, 20)):
    d.line([(x0, y), (x1 - 12, y)], fill=mau, width=3)
    d.polygon([(x1, y), (x1 - 16, y - 9), (x1 - 16, y + 9)], fill=mau)


def ve_hinh_3_1():
    """Hinh 3.1. Quy trinh nghien cuu tong quat."""
    RONG, CAO = 2000, 560
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    cac_buoc = [
        ("Giai đoạn 1\nChuẩn bị dữ liệu", "Bộ vector NIST FIPS 204\n(45 mẫu thuần, SHA-256)\nTập tài liệu 1 KiB, 64 KiB, 1 MiB"),
        ("Giai đoạn 2\nKiểm thử độ đúng", "24 tình huống đúng và lỗi\n45 vector chuẩn NIST\nGhi nhận 0 sai sót"),
        ("Giai đoạn 3\nĐo hiệu năng", "Ubuntu 24.04 / OpenSSL 3.5.9\n3 lượt x 100 lần (5.400 mẫu)\nTrộn thứ tự, giữ mọi mẫu"),
        ("Giai đoạn 4\nPhân tích thống kê", "Mean, Median, P95\nBootstrap 95% CI (2.000 lần)\nPermutation + hiệu chỉnh Holm"),
    ]
    bw, bh = 410, 320
    khoang_cach = 75
    x_dau = (RONG - (4 * bw + 3 * khoang_cach)) // 2
    y0 = 120

    for i, (dau, noi_dung) in enumerate(cac_buoc):
        x = x_dau + i * (bw + khoang_cach)
        # Header box
        d.rectangle([(x, y0), (x + bw, y0 + 100)], fill=(235, 240, 246), outline=(25, 45, 75), width=3)
        ve_chu_giua(d, (x + 10, y0 + 8, x + bw - 10, y0 + 92), dau, lay_phong(28, True), (15, 35, 65))
        # Body box
        d.rectangle([(x, y0 + 100), (x + bw, y0 + bh)], fill=(255, 255, 255), outline=(25, 45, 75), width=3)
        ve_chu_giua(d, (x + 14, y0 + 112, x + bw - 14, y0 + bh - 12), noi_dung, lay_phong(23, False), (25, 25, 25), cach_dong=10)
        if i < 3:
            ve_mui_ten_phai(d, x + bw + 8, x + bw + khoang_cach - 8, y0 + bh // 2, (25, 45, 75))

    ve_chu_giua(d, (0, 26, RONG, 86), "Quy trình thực nghiệm so sánh RSA-PSS, ECDSA và ML-DSA", lay_phong(34, True), (0, 0, 0))
    anh.save(THU_MUC_HINH / "Anh_01.png", dpi=(300, 300))


def ve_hinh_3_2():
    """Hinh 3.2. Luong nghiep vu ky so, xac minh va chuyen doi linh hoat thuat toan."""
    RONG, CAO = 2000, 560
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    cac_hop = [
        "1. Yêu cầu thao tác\nSinh khóa / Ký /\nXác minh tài liệu",
        "2. Lớp chọn thuật toán\nRSA-3072 PSS\nECDSA P-256\nML-DSA-44",
        "3. Kiểm tra đầu vào\nTồn tại tệp, tính tương\nthích khóa và cấu hình",
        "4. Thực thi mật mã\nThư viện chuẩn\nOpenSSL 3.5.9",
        "5. Đầu ra và nhật ký\nTệp chữ ký tách rời\nKết quả Hợp lệ / Từ chối",
    ]
    bw, bh = 335, 260
    khoang_cach = 55
    x_dau = (RONG - (5 * bw + 4 * khoang_cach)) // 2
    y0 = 150

    for i, van_ban in enumerate(cac_hop):
        x = x_dau + i * (bw + khoang_cach)
        to_mau = (242, 246, 250) if i == 1 else (255, 255, 255)
        d.rectangle([(x, y0), (x + bw, y0 + bh)], fill=to_mau, outline=(0, 0, 0), width=3)
        ve_chu_giua(d, (x + 12, y0 + 12, x + bw - 12, y0 + bh - 12), van_ban, lay_phong(23, i == 1), (0, 0, 0), cach_dong=8)
        if i < 4:
            ve_mui_ten_phai(d, x + bw + 6, x + bw + khoang_cach - 6, y0 + bh // 2, (0, 0, 0))

    ve_chu_giua(d, (0, 32, RONG, 92), "Luồng nghiệp vụ ký số tài liệu theo kiến trúc linh hoạt mật mã", lay_phong(34, True), (0, 0, 0))
    ve_chu_giua(d, (0, 450, RONG, 520), "Cấu hình từng thuật toán được khóa cố định, không tự động chuyển đổi hoặc hạ cấp khi gặp lỗi.", lay_phong(24, False), (60, 60, 60))
    anh.save(THU_MUC_HINH / "Anh_02.png", dpi=(300, 300))


def ve_hinh_4_1():
    """Hinh 4.1. Do tre trung binh kem khoang tin cay 95% theo co tai lieu (Ky va Xac minh)."""
    RONG, CAO = 2200, 1050
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    bang_o = {(c["algorithm"], c["size_bytes"], c["operation"]): c for c in THONG_KE["summary_cells"]}
    cac_mau = {
        "rsa-pss": (47, 85, 151),
        "ecdsa": (84, 130, 53),
        "ml-dsa": (197, 90, 17),
    }
    cac_ten = {"rsa-pss": "RSA-3072 PSS", "ecdsa": "ECDSA P-256", "ml-dsa": "ML-DSA-44"}
    cac_kich_thuoc = [(1024, "1 KiB"), (65536, "64 KiB"), (1048576, "1 MiB")]

    ve_chu_giua(d, (0, 20, RONG, 76), "Độ trễ trung bình kèm khoảng tin cậy 95% theo kích thước tài liệu (n = 300 mẫu mỗi cột)", lay_phong(34, True))

    cac_khung = [
        ("sign", "Phép ký (Sign)", 130, 1040, 13.0),
        ("verify", "Phép xác minh (Verify)", 1200, 2110, 13.0),
    ]
    y0, y1 = 150, 860

    for phep_do, ten_khung, x0, x1, y_lon_nhat in cac_khung:
        ve_chu_giua(d, (x0, 92, x1, 136), ten_khung, lay_phong(28, True), (20, 45, 75))
        for vach in range(0, 14, 2):
            ty = int(y1 - vach / y_lon_nhat * (y1 - y0))
            d.line([(x0, ty), (x1, ty)], fill=(230, 234, 238), width=2)
            nhan = f"{vach}"
            w = d.textlength(nhan, font=lay_phong(22))
            d.text((x0 - w - 14, ty - 13), nhan, fill=(40, 40, 40), font=lay_phong(22))
        d.line([(x0, y0), (x0, y1)], fill=(40, 40, 40), width=3)
        d.line([(x0, y1), (x1, y1)], fill=(40, 40, 40), width=3)
        d.text((x0 - 85, y0 - 38), "ms", fill=(40, 40, 40), font=lay_phong(23, True))

        rong_nhom = (x1 - x0) / 3.0
        rong_cot = 68
        for gi, (sz, nhan_co_ngan) in enumerate(cac_kich_thuoc):
            gx = x0 + gi * rong_nhom
            ve_chu_giua(d, (gx, y1 + 14, gx + rong_nhom, y1 + 52), nhan_co_ngan, lay_phong(25, True))
            day_dau = gx + (rong_nhom - 3 * rong_cot - 2 * 14) / 2
            for ai, thuat_toan in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
                c = bang_o[(thuat_toan, sz, phep_do)]
                bx = day_dau + ai * (rong_cot + 14)
                by = y1 - c["mean_ms"] / y_lon_nhat * (y1 - y0)
                d.rectangle([(bx, by), (bx + rong_cot, y1)], fill=cac_mau[thuat_toan], outline=(30, 30, 30), width=1)
                # 95% CI error bar
                ylo = y1 - c["ci95_lo"] / y_lon_nhat * (y1 - y0)
                yhi = y1 - c["ci95_hi"] / y_lon_nhat * (y1 - y0)
                cx = bx + rong_cot / 2
                d.line([(cx, yhi), (cx, ylo)], fill=(0, 0, 0), width=3)
                d.line([(cx - 8, yhi), (cx + 8, yhi)], fill=(0, 0, 0), width=3)
                d.line([(cx - 8, ylo), (cx + 8, ylo)], fill=(0, 0, 0), width=3)
                # Data label
                chu_so = so_kieu_viet(c["mean_ms"], 2)
                vw = d.textlength(chu_so, font=lay_phong(20, True))
                d.text((cx - vw / 2, yhi - 28), chu_so, fill=(10, 10, 10), font=lay_phong(20, True))

    # Legend
    lx = 640
    ly = 955
    for thuat_toan in ("rsa-pss", "ecdsa", "ml-dsa"):
        d.rectangle([(lx, ly), (lx + 32, ly + 24)], fill=cac_mau[thuat_toan], outline=(30, 30, 30))
        d.text((lx + 44, ly - 3), cac_ten[thuat_toan], fill=(0, 0, 0), font=lay_phong(25, True))
        lx += 330

    anh.save(THU_MUC_HINH / "Anh_03.png", dpi=(300, 300))


def ve_hinh_4_2():
    """Hinh 4.2. Kich thuoc khoa (DER) va chu ky theo thuat toan (bieu do cot ngang)."""
    RONG, CAO = 2000, 880
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    ve_chu_giua(d, (0, 22, RONG, 76), "So sánh kích thước khóa (định dạng DER) và chữ ký (đơn vị: byte)", lay_phong(34, True))

    cac_loai = [
        ("Khóa riêng (DER)", {"rsa-pss": 1767, "ecdsa": 121, "ml-dsa": 2626}),
        ("Khóa công khai (SPKI DER)", {"rsa-pss": 422, "ecdsa": 91, "ml-dsa": 1334}),
        ("Chữ ký (Signature)", {"rsa-pss": 384, "ecdsa": 71, "ml-dsa": 2420}),
    ]
    cac_mau = {"rsa-pss": (47, 85, 151), "ecdsa": (84, 130, 53), "ml-dsa": (197, 90, 17)}
    cac_ten = {"rsa-pss": "RSA-3072 PSS", "ecdsa": "ECDSA P-256", "ml-dsa": "ML-DSA-44"}

    x0, x1 = 430, 1860
    y0, y1 = 120, 740
    xmax = 3000.0

    for vach in range(0, 3001, 500):
        tx = int(x0 + vach / xmax * (x1 - x0))
        d.line([(tx, y0), (tx, y1)], fill=(230, 234, 238), width=2)
        nhan_vach = f"{vach:,}".replace(",", ".")
        tw = d.textlength(nhan_vach, font=lay_phong(22))
        d.text((tx - tw / 2, y1 + 12), nhan_vach, fill=(40, 40, 40), font=lay_phong(22))
    d.line([(x0, y0), (x0, y1)], fill=(40, 40, 40), width=3)
    d.line([(x0, y1), (x1, y1)], fill=(40, 40, 40), width=3)

    cao_nhom = (y1 - y0) / 3.0
    cao_cot = 44
    for gi, (nhan_cot, cac_gia_tri) in enumerate(cac_loai):
        gy = y0 + gi * cao_nhom
        ve_chu_giua(d, (20, gy, x0 - 20, gy + cao_nhom), nhan_cot, lay_phong(25, True))
        y_dau = gy + (cao_nhom - 3 * cao_cot - 2 * 12) / 2
        for ai, thuat_toan in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
            v = cac_gia_tri[thuat_toan]
            by = y_dau + ai * (cao_cot + 12)
            bx = x0 + v / xmax * (x1 - x0)
            d.rectangle([(x0, by), (bx, by + cao_cot)], fill=cac_mau[thuat_toan], outline=(30, 30, 30), width=1)
            chuoi_so = "70–72 B (TB 71)" if (nhan_cot.startswith("Chữ ký") and thuat_toan == "ecdsa") else f"{v:,} B".replace(",", ".")
            d.text((bx + 12, by + 8), chuoi_so, fill=(10, 10, 10), font=lay_phong(22, True))

    lx, ly = 540, 805
    for thuat_toan in ("rsa-pss", "ecdsa", "ml-dsa"):
        d.rectangle([(lx, ly), (lx + 32, ly + 24)], fill=cac_mau[thuat_toan], outline=(30, 30, 30))
        d.text((lx + 44, ly - 3), cac_ten[thuat_toan], fill=(0, 0, 0), font=lay_phong(25, True))
        lx += 330

    anh.save(THU_MUC_HINH / "Anh_04.png", dpi=(300, 300))


def ve_hinh_4_3():
    """Hinh 4.3. Chenh lech do tre trung binh kem 95% CI va p-value hieu chinh Holm."""
    pw = THONG_KE["pairwise_tests"]
    m = len(pw)
    da_danh_so = sorted(enumerate(pw), key=lambda x: x[1]["p_value"])
    p_holm = [0.0] * m
    rmax = 0.0
    for thu_hang, (oi, ban_ghi) in enumerate(da_danh_so):
        rmax = max(rmax, min(1.0, ban_ghi["p_value"] * (m - thu_hang)))
        p_holm[oi] = rmax

    bang_tra = {}
    for i, ban_ghi in enumerate(pw):
        ban_ghi_2 = dict(ban_ghi)
        ban_ghi_2["p_holm"] = p_holm[i]
        bang_tra[(ban_ghi["size_bytes"], ban_ghi["operation"], ban_ghi["alg_a"], ban_ghi["alg_b"])] = ban_ghi_2

    RONG, CAO = 2200, 1120
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    ve_chu_giua(d, (0, 20, RONG, 74), "Chênh lệch độ trễ trung bình kèm khoảng tin cậy 95% và p-value hiệu chỉnh Holm", lay_phong(34, True))

    nhan_kich_thuoc = {1024: "1 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
    nhan_cap = {
        ("ml-dsa", "rsa-pss"): "ML-DSA trừ RSA-PSS",
        ("ml-dsa", "ecdsa"): "ML-DSA trừ ECDSA",
        ("rsa-pss", "ecdsa"): "RSA-PSS trừ ECDSA",
    }
    cac_khung = [
        ("sign", "Phép ký (ms)", 430, 1080),
        ("verify", "Phép xác minh (ms)", 1350, 2000),
    ]
    xmin, xmax = -2.5, 4.5
    y_dinh, cao_hang = 148, 86
    cac_hang = [(s, p) for s in (1024, 65536, 1048576) for p in (("ml-dsa", "rsa-pss"), ("ml-dsa", "ecdsa"), ("rsa-pss", "ecdsa"))]

    def doi_sang_x(gia_tri, x0, x1):
        return x0 + (gia_tri - xmin) / (xmax - xmin) * (x1 - x0)

    for phep_do, ten_khung, x0, x1 in cac_khung:
        ve_chu_giua(d, (x0, 88, x1, 132), ten_khung, lay_phong(27, True), (20, 45, 75))
        for vach in (-2, -1, 0, 1, 2, 3, 4):
            tx = int(doi_sang_x(vach, x0, x1))
            cot = (180, 40, 40) if vach == 0 else (230, 234, 238)
            d.line([(tx, y_dinh - 8), (tx, y_dinh + len(cac_hang) * cao_hang)], fill=cot, width=3 if vach == 0 else 2)
            nhan_vach = f"{vach:+d}" if vach != 0 else "0"
            d.text((tx - 14, y_dinh + len(cac_hang) * cao_hang + 10), nhan_vach, fill=(50, 50, 50), font=lay_phong(21))

        for chi_so, (s, cap) in enumerate(cac_hang):
            cy = y_dinh + chi_so * cao_hang + cao_hang // 2
            if chi_so in (3, 6):
                d.line([(x0 - 25, y_dinh + chi_so * cao_hang), (x1 + 25, y_dinh + chi_so * cao_hang)], fill=(200, 208, 216), width=2)
            if phep_do == "sign":
                d.text((35, cy - 14), f"{nhan_kich_thuoc[s]} | {nhan_cap[cap]}", fill=(20, 20, 20), font=lay_phong(23))
            ban_ghi = bang_tra[(s, phep_do, cap[0], cap[1])]
            mx = doi_sang_x(ban_ghi["diff_ms"], x0, x1)
            lx = doi_sang_x(ban_ghi["ci95_lo"], x0, x1)
            hx = doi_sang_x(ban_ghi["ci95_hi"], x0, x1)
            co_y_nghia = ban_ghi["p_holm"] < 0.05
            cot = (24, 110, 72) if co_y_nghia else (120, 128, 136)

            d.line([(lx, cy), (hx, cy)], fill=cot, width=6)
            d.line([(lx, cy - 11), (lx, cy + 11)], fill=cot, width=4)
            d.line([(hx, cy - 11), (hx, cy + 11)], fill=cot, width=4)
            d.ellipse([(mx - 9, cy - 9), (mx + 9, cy + 9)], fill=cot, outline=(255, 255, 255), width=2)

            chuoi_p = f"p={so_kieu_viet(ban_ghi['p_holm'], 3)}*" if co_y_nghia else f"p={so_kieu_viet(ban_ghi['p_holm'], 3)} (ns)"
            chuoi_gia_tri = f"{'+' if ban_ghi['diff_ms'] >= 0 else ''}{so_kieu_viet(ban_ghi['diff_ms'], 2)} ({chuoi_p})"
            vi_tri_x = hx + 12 if hx + 240 < x1 + 185 else lx - 245
            d.text((vi_tri_x, cy - 13), chuoi_gia_tri, fill=cot, font=lay_phong(20, co_y_nghia))

    ly = CAO - 72
    d.ellipse([(60, ly), (80, ly + 20)], fill=(24, 110, 72))
    d.text((92, ly - 4), "Có ý nghĩa sau hiệu chỉnh Holm (p < 0,05): 12/18 cặp", fill=(20, 20, 20), font=lay_phong(23))
    d.ellipse([(760, ly), (780, ly + 20)], fill=(120, 128, 136))
    d.text((792, ly - 4), "Chưa phát hiện khác biệt (p ≥ 0,05): 6/18 cặp", fill=(20, 20, 20), font=lay_phong(23))

    anh.save(THU_MUC_HINH / "Anh_05.png", dpi=(300, 300))


def ve_hinh_4_4():
    """Hinh 4.4. Phan bo do tre ky qua 3 luot chay doc lap (khong cat truc tung)."""
    RONG, CAO = 2200, 1060
    anh = Image.new("RGB", (RONG, CAO), (255, 255, 255))
    d = ImageDraw.Draw(anh)

    ve_chu_giua(d, (0, 20, RONG, 74), "Phân bố độ trễ phép ký qua 3 lượt chạy độc lập (Lượt 1, Lượt 2, Lượt 3; mỗi hộp n = 100)", lay_phong(33, True))

    bang_tra = {(r["algorithm"], r["size_bytes"], r["operation"], r["round"]): r for r in THONG_KE["round_stats"]}
    cac_mau = {"rsa-pss": (47, 85, 151), "ecdsa": (84, 130, 53), "ml-dsa": (197, 90, 17)}
    cac_ten = {"rsa-pss": "RSA-PSS", "ecdsa": "ECDSA", "ml-dsa": "ML-DSA-44"}

    # Full unclipped y-range (up to 20 ms since max observed is 18.404 ms)
    y_nho_nhat, y_lon_nhat = 4.0, 20.0
    y0, y1 = 150, 880

    def doi_sang_y(v):
        return y1 - (v - y_nho_nhat) / (y_lon_nhat - y_nho_nhat) * (y1 - y0)

    cac_khung = [
        (65536, "sign", "Phép ký trên tài liệu 64 KiB", 120, 1050),
        (1048576, "sign", "Phép ký trên tài liệu 1 MiB", 1190, 2120),
    ]

    for kich_thuoc, phep_do, ten_khung, x0, x1 in cac_khung:
        ve_chu_giua(d, (x0, 92, x1, 136), ten_khung, lay_phong(27, True), (20, 45, 75))
        for vach in range(4, 21, 2):
            ty = int(doi_sang_y(vach))
            d.line([(x0, ty), (x1, ty)], fill=(230, 234, 238), width=2)
            d.text((x0 - 72, ty - 13), f"{vach} ms", fill=(50, 50, 50), font=lay_phong(21))
        d.line([(x0, y0), (x0, y1)], fill=(40, 40, 40), width=3)
        d.line([(x0, y1), (x1, y1)], fill=(40, 40, 40), width=3)

        rong_nhom = (x1 - x0) / 3.0
        for gi, thuat_toan in enumerate(("rsa-pss", "ecdsa", "ml-dsa")):
            gx = x0 + gi * rong_nhom
            cot = cac_mau[thuat_toan]
            ve_chu_giua(d, (gx, y1 + 48, gx + rong_nhom, y1 + 88), cac_ten[thuat_toan], lay_phong(25, True), cot)
            for ri, luot in enumerate((1, 2, 3)):
                ban_ghi = bang_tra[(thuat_toan, kich_thuoc, phep_do, luot)]
                cx = gx + (ri + 0.5) * (rong_nhom / 3.0)
                bw = 26
                yq1, y_trung_vi, yq3 = doi_sang_y(ban_ghi["q1_ms"]), doi_sang_y(ban_ghi["median_ms"]), doi_sang_y(ban_ghi["q3_ms"])
                gia_tri_nho_nhat, gia_tri_lon_nhat = doi_sang_y(ban_ghi["min_ms"]), doi_sang_y(ban_ghi["max_ms"])
                d.line([(cx, gia_tri_lon_nhat), (cx, yq3)], fill=cot, width=3)
                d.line([(cx, yq1), (cx, gia_tri_nho_nhat)], fill=cot, width=3)
                d.line([(cx - 11, gia_tri_lon_nhat), (cx + 11, gia_tri_lon_nhat)], fill=cot, width=3)
                d.line([(cx - 11, gia_tri_nho_nhat), (cx + 11, gia_tri_nho_nhat)], fill=cot, width=3)
                nhat = tuple(min(255, int(c * 0.25 + 255 * 0.75)) for c in cot)
                d.rectangle([(cx - bw, yq3), (cx + bw, yq1)], fill=nhat, outline=cot, width=4)
                d.line([(cx - bw, y_trung_vi), (cx + bw, y_trung_vi)], fill=(15, 15, 15), width=5)
                d.text((int(cx - 16), y1 + 12), f"L{luot}", fill=(40, 40, 40), font=lay_phong(22))

    ve_chu_giua(d, (0, CAO - 62, RONG, CAO - 16), "Hộp biểu diễn khoảng tứ phân vị Q1 đến Q3, vạch đen là trung vị, hai đầu râu là giá trị nhỏ nhất và lớn nhất thực tế (trục tung đầy đủ đến 20 ms).", lay_phong(22), (60, 60, 60))
    anh.save(THU_MUC_HINH / "Anh_06.png", dpi=(300, 300))


if __name__ == "__main__":
    ve_hinh_3_1()
    ve_hinh_3_2()
    ve_hinh_4_1()
    ve_hinh_4_2()
    ve_hinh_4_3()
    ve_hinh_4_4()
    print("Generated 6 figures in:", THU_MUC_HINH)
