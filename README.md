# So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu

Kho lưu trữ trọn bộ mã nguồn, dữ liệu kiểm thử NIST, kết quả thực nghiệm (5.400 mẫu Ubuntu), báo cáo Word (42 trang, 7 chương).

- **Sinh viên:** Nguyễn Phước Thịnh — MSSV: `1150070040` — Lớp: `11_ĐH_TMĐT`
- **Trường:** Đại học Tài nguyên và Môi trường TP.HCM (HCMUNRE) — Khoa CNTT
- **Giảng viên hướng dẫn:** ThS. Phạm Trọng Huynh
- **Học phần:** An toàn hệ thống thông tin

---

## Cấu trúc thư mục

```text
1150070040_NguyenPhuocThinh_ATBMHTTT/
├── README.md                        # Tổng quan & hướng dẫn chạy nhanh
├── YeuCau.txt                       # Đề bài và yêu cầu gốc của giảng viên
├── scripts/install_openssl_359.sh   # Script cài OpenSSL 3.5.9 trên Ubuntu 24.04
├── SourceCode/                      # Mã nguồn chính: so sánh RSA-PSS, ECDSA, ML-DSA
│   ├── config.py, common.py, crypto.py, cli.py
│   ├── prepare_vectors.py, test_cases.py, test_vectors.py, benchmark.py
│   ├── analyze_results.py           # Tính 95% Bootstrap CI & Permutation p-value
│   ├── vector-mldsa/                # Bộ vector NIST FIPS 204 (public, có SHA-256)
│   └── results/                     # Kết quả chạy thật trên Ubuntu (5.400 mẫu + 2 lần phụ)
├── ChungMinh/                       # Minh chứng
│   ├── report/                      # Báo cáo Word, hình trong báo cáo (figures/), script tạo báo cáo
│   └── screenshots/                 # Ảnh minh họa dựng từ nhật ký chạy trên Ubuntu 24.04
└── BaiBao/LBAA/                     # Bài báo nền (DOI 10.1093/cybsec/tyaf004) và phần tìm hiểu giữa kỳ
    ├── tyaf004.pdf
    ├── MoPhongLBAA/                 # Mô phỏng LBAA bằng C#
    ├── Scyther/                     # Mô hình kiểm chứng Scyther
    └── luu-do-lbaa.drawio, lbaa_flow_explainer.html
```

### Danh mục ảnh minh chứng

`Anh_01`, `Anh_02` là sơ đồ; `Anh_03` đến `Anh_06` là biểu đồ vẽ từ số liệu đo. `Anh_07` đến `Anh_11` là ảnh minh họa dựng từ nhật ký terminal.

| Ảnh | Nội dung | Thư mục |
|---|---|---|
| `Anh_01.png` | Quy trình nghiên cứu | `ChungMinh/report/figures/` |
| `Anh_02.png` | Luồng ký và xác minh | `ChungMinh/report/figures/` |
| `Anh_03.png` | Độ trễ ký và xác minh | `ChungMinh/report/figures/` |
| `Anh_04.png` | Kích thước khóa và chữ ký | `ChungMinh/report/figures/` |
| `Anh_05.png` | Kiểm định Holm và khoảng tin cậy | `ChungMinh/report/figures/` |
| `Anh_06.png` | Độ ổn định qua 3 lượt chạy | `ChungMinh/report/figures/` |
| `Anh_07.png` | Kiểm tra môi trường và dữ liệu | `ChungMinh/screenshots/` |
| `Anh_08.png` | Chạy 24 ca kiểm thử | `ChungMinh/screenshots/` |
| `Anh_09.png` | Chạy vector NIST | `ChungMinh/screenshots/` |
| `Anh_10.png` | Demo ký và xác minh | `ChungMinh/screenshots/` |
| `Anh_11.png` | Benchmark trên Ubuntu | `ChungMinh/screenshots/` |

---

## Chạy nhanh trên máy mới

### 1. Trên Ubuntu 24.04 (VMware / WSL 2) — chạy chương trình chính
```bash
git clone -b nop_bai https://github.com/thinh082/1150070040_NguyenPhuocThinh_ATBMHTTT.git
cd 1150070040_NguyenPhuocThinh_ATBMHTTT

# Cài OpenSSL 3.5.9 vào /opt/openssl-3.5 (không đụng OpenSSL hệ thống)
sudo bash scripts/install_openssl_359.sh

# Kiểm tra môi trường, dữ liệu NIST và chạy kiểm thử
cd SourceCode
python3 cli.py doctor
python3 prepare_vectors.py
python3 test_cases.py
python3 test_vectors.py

# Sinh khóa, ký và xác minh một tài liệu (thay ml-dsa bằng rsa-pss hoặc ecdsa)
python3 cli.py keygen --alg ml-dsa
python3 cli.py sign --alg ml-dsa --file examples/document.txt
python3 cli.py verify --alg ml-dsa --file examples/document.txt

# Chạy benchmark nhanh (hoặc --rounds 3 --iterations 100 --warmup 3 cho 5.400 mẫu)
python3 benchmark.py --rounds 1 --iterations 10 --warmup 2
```

### 2. Trên Windows — dựng lại báo cáo Word / hình ảnh (nếu cần chỉnh sửa)
```powershell
pip install python-docx pymupdf pillow numpy
python ChungMinh/report/scripts/generate_report_figures.py
python ChungMinh/report/scripts/build_report_docx.py
```
