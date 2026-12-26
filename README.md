# Thinh_H — So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu

Kho lưu trữ trọn bộ mã nguồn, dữ liệu kiểm thử NIST, kết quả thực nghiệm (5.400 mẫu Ubuntu), báo cáo Word (41 trang, 7 chương), slide PowerPoint thuần (18 trang) và tài liệu bàn giao ngữ cảnh để tiếp tục làm việc trên máy khác.

- **Sinh viên:** Nguyễn Phước Thịnh — MSSV: `1150070040` — Lớp: `11_ĐH_TMĐT`
- **Trường:** Đại học Tài nguyên và Môi trường TP.HCM (HCMUNRE) — Khoa CNTT
- **Giảng viên hướng dẫn:** ThS. Phạm Trọng Huỳnh
- **Học phần:** An toàn hệ thống thông tin

> **Nếu bạn clone repo này sang máy mới và làm tiếp cùng AI (Antigravity / Claude Code / Codex):** hãy yêu cầu AI đọc ngay file **[`HANDOFF_CONTEXT.md`](./HANDOFF_CONTEXT.md)** trước khi chỉnh sửa bất kỳ file nào!

---

## Cấu trúc thư mục

```text
Thinh_H/
├── README.md                                  # Tổng quan & hướng dẫn chạy nhanh
├── HANDOFF_CONTEXT.md                         # NGỮ CẢNH BÀN GIAO 100% cho máy mới & AI
├── YeuCau.txt                                 # Đề bài và yêu cầu gốc của giảng viên
├── tyaf004.pdf / tyaf004_dich_tieng_viet.md   # Bài báo nền LBAA (DOI 10.1093/cybsec/tyaf004)
├── Context/                                   # Phân tích tóm tắt bài báo nền LBAA
├── scripts/install_openssl_359.sh             # Script cài OpenSSL 3.5.9 trên Ubuntu 24.04
├── signature-demo/                            # Mã nguồn cốt lõi CLI + kiểm thử + benchmark
│   ├── config.py, common.py, crypto.py, cli.py
│   ├── prepare_vectors.py, test_cases.py, test_vectors.py, benchmark.py
│   ├── analyze_results.py                     # Tính 95% Bootstrap CI & Permutation p-value
│   ├── vector-mldsa/                          # Bộ vector NIST FIPS 204 (public, có SHA-256)
│   └── results/                               # Toàn bộ kết quả chạy thật trên Ubuntu (5.400 mẫu + 2 lần phụ)
├── output/
│   ├── PLAN_BAO_CAO_CUOI_MON.md               # Kế hoạch chi tiết 7 chương (đồng soạn với Claude Opus 5.6)
│   ├── ppt/
│   │   ├── 1150070040_NguyenPhuocThinh_11TMDT_BCCK_DoAn.pptx  # Slide cuối kỳ 18 trang (bản mới nhất)
│   │   └── KichBanThuyetTrinh_18Slide.md      # Kịch bản thuyết trình 18 slide dạng nghiệp vụ
│   ├── report/
│   │   ├── 1150070040_NguyenPhuocThinh_BaoCaoCuoiMon.docx     # Báo cáo Word 41 trang (7 chương)
│   │   ├── figures/                           # Logo HCMUNRE + 6 hình học thuật 300 DPI
│   │   └── scripts/                           # build_report_docx.py & generate_report_figures.py
│   ├── screenshots/                           # 5 ảnh minh họa nhật ký chạy trên Ubuntu 24.04
│   └── NopBai_1150070040_NguyenPhuocThinh/    # Gói nộp bài sạch sẵn sàng nén ZIP (0 secret)
├── MoPhongLBAA/                               # Mã nguồn C# mô phỏng LBAA (giữa kỳ)
└── Scyther/LBAA_test_hash.spdl                # Mô hình kiểm chứng Scyther (giữa kỳ)
```

---

## Chạy nhanh trên máy mới

### 1. Trên Ubuntu 24.04 (VMware / WSL 2) — chạy chương trình chính
```bash
git clone https://github.com/thinh082/Thinh_H.git
cd Thinh_H

# Cài OpenSSL 3.5.9 vào /opt/openssl-3.5 (không đụng OpenSSL hệ thống)
sudo bash scripts/install_openssl_359.sh

# Kiểm tra môi trường, dữ liệu NIST và chạy kiểm thử
cd signature-demo
python3 cli.py doctor
python3 prepare_vectors.py
python3 test_cases.py
python3 test_vectors.py

# Chạy benchmark nhanh (hoặc --rounds 3 --iterations 100 --warmup 3 cho 5.400 mẫu)
python3 benchmark.py --rounds 1 --iterations 10 --warmup 2
```

### 2. Trên Windows — dựng lại báo cáo Word / hình ảnh (nếu cần chỉnh sửa)
```powershell
pip install python-docx python-pptx pillow numpy
python output/report/scripts/generate_report_figures.py
python output/report/scripts/build_report_docx.py
```
*(Lưu ý: xem kỹ `HANDOFF_CONTEXT.md` trước khi chạy lại `signature-demo/build_final_ppt.py` vì file `.pptx` trong `output/ppt/` đã có các chỉnh sửa thủ công trực tiếp của sinh viên).*
