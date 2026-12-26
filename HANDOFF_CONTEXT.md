# HANDOFF CONTEXT — ĐỒ ÁN & BÁO CÁO TIỂU LUẬN CUỐI MÔN

> **Hướng dẫn cho AI / người tiếp nhận trên máy mới:** Đọc toàn bộ file này trước khi thực hiện bất kỳ thay đổi nào. File này chứa 100% ngữ cảnh, quy định bắt buộc của giảng viên, các quyết định đã chốt, trạng thái hiện tại của từng sản phẩm và cảnh báo tránh ghi đè dữ liệu đã chỉnh sửa.

---

## 1. Thông tin hành chính & Đề tài
- **Trường:** Trường Đại học Tài nguyên và Môi trường TP. Hồ Chí Minh (**HCMUNRE**) — **KHÔNG phải HUTECH** (video mẫu của thầy dùng slide HUTECH cũ, logo trường của sinh viên là `output/report/figures/logo_hcmunre.png`).
- **Khoa:** Khoa Công nghệ Thông tin.
- **Học phần:** An toàn hệ thống thông tin.
- **Giảng viên hướng dẫn:** **ThS. Phạm Trọng Huỳnh**.
- **Sinh viên thực hiện:** **Nguyễn Phước Thịnh** — MSSV: **1150070040** — Lớp: **11_ĐH_TMĐT** (trên slide ghi gọn `11TMDT`, trên báo cáo Word ghi `11_ĐH_TMĐT`) — Khóa: **2022 - 2026**.
- **Đề tài chính:** **So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu**.
- **Bài báo nền được giao (`YeuCau.txt`):** Fathenojavan, S., Moeini, A., & Haj Seyyed Javadi, H. (2025). *A post-quantum lattice-based lightweight anonymous authentication scheme for IoT.* Journal of Cybersecurity, 11(1), tyaf004. **DOI:** `https://doi.org/10.1093/cybsec/tyaf004` (file gốc `tyaf004.pdf` có sẵn trong repo).

---

## 2. Quy định BẮT BUỘC của giảng viên (vi phạm là rớt / không chấm)
1. **Độ dài báo cáo Word:** **Tuyệt đối không quá 45 trang** (quá 45 trang thầy không chấm). Hiện tại đã chốt ở **41 trang tổng cộng** (2 bìa + 4 trang La Mã `i–iv` + 35 trang phần chính `1–35`, Chương 1–7 là 34 trang).
2. **Cấu trúc đúng 7 chương + Tài liệu tham khảo:**
   - `CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI`
   - `CHƯƠNG 2: MỤC TIÊU NGHIÊN CỨU`
   - `CHƯƠNG 3: DỮ LIỆU VÀ PHƯƠNG PHÁP`
   - `CHƯƠNG 4: KẾT QUẢ THỰC NGHIỆM`
   - `CHƯƠNG 5: THẢO LUẬN`
   - `CHƯƠNG 6: GIỚI HẠN NGHIÊN CỨU`
   - `CHƯƠNG 7: KẾT LUẬN`
   - `TÀI LIỆU THAM KHẢO`
3. **Tài liệu tham khảo (DOI):**
   - **CẤM TUYỆT ĐỐI nguồn `arXiv`** (preprint free chưa phản biện, DOI đầu `10.48550/...`). Thầy chấm bằng AI tự train nên soi rất kỹ nguồn arXiv và DOI ảo.
   - Sinh viên đã chốt **chỉ giữ đúng 1 DOI duy nhất đã đọc toàn văn và xác minh 100%:** `https://doi.org/10.1093/cybsec/tyaf004` (tạp chí Q1 Oxford University Press). Chỉ bổ sung thêm DOI nếu sinh viên tự bấm link mở đọc và yêu cầu rõ ràng.
4. **Văn phong chống mùi AI & Nghiệp vụ hóa:**
   - **KHÔNG dùng các ký tự cấm:** `=>`, `->`, `→`, `$$`, `—` (em-dash), emoji, icon.
   - **KHÔNG coding hóa lan man** ở các phần tổng quan/nghiệp vụ (không nhắc tên file `.py`, tên hàm `read_text`, cờ `--alg`, `exit 2` trong lời văn nghiệp vụ). Chỉ dùng thuật ngữ kỹ thuật đúng ở phần thuật toán mật mã, kiểm thử và thống kê.
   - Trung thực khoa học: luôn nêu rõ thời gian đo là **trọn gói lệnh OpenSSL CLI** (không phải lõi C thuần), không tuyên bố vượt bài nền LBAA, giữ nguyên mọi mẫu đo, công bố rõ giới hạn file 0 byte của OpenSSL `pkeyutl` với ML-DSA.
5. **Quy định định dạng Word (đã chốt theo mẫu ĐATN HCMUNRE):**
   - Khổ A4 (`21 × 29,7 cm`), lề Trái `3,0 cm`, Phải `2,0 cm`, Trên `2,5 cm`, Dưới `2,5 cm`.
   - Font **Times New Roman**, **tối thiểu `13pt`** trên toàn bộ văn bản, bảng, chú thích, mục lục; tiêu đề chương (Heading 1) **`14pt` đậm IN HOA**; tên đề tài trên bìa **`16pt`**.
   - **2 trang bìa tách Section:** Trang 1 (Bìa chính) có khung **viền đôi màu đen** (`w:pgBorders double`, màu `000000` — lưu ý ONLYOFFICE hiển thị thành 1 nét nhưng Microsoft Word hiển thị đúng viền đôi); Trang 2 (Bìa phụ) **không có viền**. Đầu bìa bắt đầu từ `TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH` (không có dòng `BỘ TÀI NGUYÊN VÀ MÔI TRƯỜNG`). Không có dòng chú thích nghiêng dưới tên đề tài; khối thông tin SV/GVHD căn bằng tab stop thẳng hàng (không đặt trong bảng/khung).
   - Đánh số trang 3 phần: 2 bìa không số → Phần đầu đánh La Mã `i` đến `iv` → `CHƯƠNG 1` bắt đầu từ trang `1` đến `35`.
6. **Quy định Slide PowerPoint:**
   - **Thuần PowerPoint (`.pptx`), KHÔNG dùng Canva**, font **Times New Roman**, cỡ chữ `14pt`/`18pt`.
   - **Chống kiểu AI:** nền trắng thuần, chữ đen, không thanh màu mép trên/trái, không kẻ ngang dưới tiêu đề, không lặp logo trường ở từng slide (chỉ đặt logo ở Slide 1), không hộp/card bo tròn màu nền hay đổ bóng, không hộp ghi chú vàng, chỉ dùng chấm tròn (`•`), bảng trắng đen, sơ đồ chữ nhật trắng viền đen và biểu đồ PowerPoint native.

---

## 3. Trạng thái hiện tại của toàn bộ sản phẩm (Đã hoàn thành)

### A. Mã nguồn & Thực nghiệm (`signature-demo/`)
- **8 file cốt lõi (100% Python standard library, không cần `pip install`):**
  - `config.py`: khóa 3 cấu hình baseline (`rsa-pss`: RSA-3072/PSS/SHA-256/MGF1/salt 32B; `ecdsa`: P-256/SHA-256/DER; `ml-dsa`: ML-DSA-44/pure/context rỗng/randomized), `OPENSSL = /opt/openssl-3.5/bin/openssl`, `SEED = 2026`.
  - `common.py`, `crypto.py`, `cli.py`: CLI `doctor`, `keygen`, `sign`, `verify`.
  - `prepare_vectors.py`: **đã rút gọn thành đọc 100% file local** (`vector-mldsa/prompt.json`, `expectedResults.json`, `manifest.json`), đã bỏ code `urllib` tải mạng theo yêu cầu sinh viên.
  - `test_cases.py`: 24 ca tích hợp/tiêu cực (8 ca × 3 thuật toán) → **24/24 PASS** trên Ubuntu / OpenSSL 3.5.9.
  - `test_vectors.py`: đối chiếu NIST ACVP `ML-DSA-sigVer-FIPS204` (`tgId 1, 3, 5` — `external/pure`, gồm ML-DSA-44/65/87) → **45/45 PASS** (`135 SKIP`, `0` false accept, `0` false reject).
  - `benchmark.py`: đo 3 lượt × 100 lần × 3 thuật toán × 3 cỡ tệp (`1 KiB`, `64 KiB`, `1 MiB`) × 2 thao tác = **5.400 mẫu** (`0` lỗi).
- **Script thống kê:** `analyze_results.py` → tạo `results/analysis_ubuntu_20261018/stats_summary.json` (Bootstrap 95% CI 2.000 lần + Permutation test 5.000 lần; sau hiệu chỉnh Holm trên 18 cặp so sánh còn **12/18 cặp có ý nghĩa** ở mức 5%).
- **Dữ liệu đo thật đã lưu trong `signature-demo/results/`:**
  - Lần đo chính (18/10, 5.400 mẫu): `results/ubuntu-20261018/benchmark/20261018T045835_931302Z/`
  - Lần đo phụ 1 (20/10, 1.620 mẫu): `results/user-run-20261020-011839/`
  - Lần đo phụ 2 (20/10, 1.620 mẫu): `results/ubuntu-20261020-30/20261020T013412_819065Z/`

### B. Kết quả số liệu cốt lõi đã kiểm chứng (KHÔNG bịa số)
- **Độ trễ trung bình lần đo chính (ms, n = 300/ô):**
  - `1 KiB`: Sign RSA `9,234`, ECDSA `6,778`, ML-DSA `7,446` | Verify RSA `5,774`, ECDSA `5,798`, ML-DSA `5,726`.
  - `64 KiB`: Sign RSA `9,155`, ECDSA `6,866`, ML-DSA `7,753` | Verify RSA `5,846`, ECDSA `5,864`, ML-DSA `5,987`.
  - `1 MiB`: Sign RSA `10,282`, ECDSA `7,740`, ML-DSA `11,347` | Verify RSA `6,784`, ECDSA `6,724`, ML-DSA `9,627`.
- **Kích thước thực đo (bytes):**
  - Chữ ký: ECDSA `70–72 B` (TB `70,96 B`), RSA-3072 `384 B`, ML-DSA-44 `2.420 B` (**34,1× ECDSA**, **6,3× RSA-PSS**).
  - Public SPKI DER: ECDSA `91 B`, RSA-3072 `422 B`, ML-DSA-44 `1.334 B` (**14,7× ECDSA**, **3,2× RSA-PSS**).
  - Private DER: ECDSA `121 B`, RSA-3072 `1.766–1.768 B`, ML-DSA-44 `2.626 B`.
- **Kiểm tra độ nhạy (9 lượt trên 3 lần chạy Ubuntu):** 3 kết luận vững tuyệt đối **9/9 lượt** (ML-DSA xác minh chậm nhất ở 1 MiB; ML-DSA ký chậm hơn ECDSA ở 1 MiB; ML-DSA ký nhanh hơn RSA-PSS ở 1 KiB và 64 KiB).

### C. Báo cáo Word (`.docx`) — ĐÃ HOÀN TẤT
- **File chính:** `output/report/1150070040_NguyenPhuocThinh_BaoCaoCuoiMon.docx` (đồng bộ trùng SHA-256 sang `output/NopBai_1150070040_NguyenPhuocThinh/`).
- **Script dựng lại:** `output/report/scripts/build_report_docx.py` và `output/report/scripts/generate_report_figures.py`.
- **Thông số đã kiểm tra trên ONLYOFFICE PDF:** 41 trang (2 bìa + `i–iv` + `1–35`), 69/69 dòng mục lục & danh mục khớp số trang thật, 20 bảng có số, 8 hình, 1 DOI (`10.1093/cybsec/tyaf004`), chữ tối thiểu 13pt, 0 ký tự cấm.
- **Lưu ý khi chỉnh trên máy mới:** Trong `build_report_docx.py` và `generate_report_figures.py`, biến `ROOT` hiện đang trỏ `Path(r"D:\mon hoc\ThinhAndTuan\Thinh")` → nếu chạy lại trên máy mới ở đường dẫn khác, đổi `ROOT = Path(__file__).resolve().parents[3]` là chạy tự động theo đường dẫn tương đối.

### D. Slide PowerPoint (`.pptx`) — ĐÃ HOÀN TẤT (CẢNH BÁO QUAN TRỌNG)
- **File mới nhất:** `output/ppt/1150070040_NguyenPhuocThinh_11TMDT_BCCK_DoAn.pptx` (18 slide, Times New Roman, 100% bảng & biểu đồ PowerPoint native, ảnh duy nhất là logo HCMUNRE ở Slide 1).
- **CẢNH BÁO:** Sinh viên đã **chỉnh tay trực tiếp** một số slide trên file `.pptx` này (xóa cột 4 Slide 12, xóa cột 5 Slide 11, sửa tiêu đề, đổi GVHD thành `ThS. Phạm Trọng Huỳnh`). **TUYỆT ĐỐI KHÔNG chạy đè `signature-demo/build_final_ppt.py`** kẻo mất các chỉnh sửa tay đó — nếu cần sửa thêm trên slide, hãy mở và sửa trực tiếp (in-place) trên file `.pptx` bằng `python-pptx` hoặc PowerPoint/ONLYOFFICE!
- **Kịch bản thuyết trình 18 slide (dạng nghiệp vụ):** `output/ppt/KichBanThuyetTrinh_18Slide.md`.

### E. Gói nộp bài sạch (`output/NopBai_1150070040_NguyenPhuocThinh/`)
- Đã đóng gói sẵn Word + PPTX + code sạch `signature-demo/` + bằng chứng `evidence/`.
- Đã quét bảo mật: **0 file `.pem`, 0 file `.key`, 0 `id_ed25519`, 0 chuỗi `PRIVATE KEY`**.

---

## 4. Hướng dẫn dựng lại môi trường Ubuntu 24.04 & SSH trên máy mới
1. **VMware Workstation (hoặc WSL 2):**
   - Khuyến nghị: Ubuntu 24.04 LTS, `1 processor × 2 cores`, `4 GB RAM`, card mạng **NAT**.
   - Nếu Ubuntu Desktop bị lỗi mạng/Netplan cũ, dùng `renderer: NetworkManager` với `dhcp4: true`.
2. **Cài SSH trên Ubuntu:**
   ```bash
   sudo apt update && sudo apt install -y openssh-server
   sudo systemctl enable --now ssh
   ip -4 addr show | grep inet
   ```
3. **Cài OpenSSL 3.5.9 (vào `/opt/openssl-3.5`, không đụng OpenSSL hệ thống):**
   ```bash
   sudo bash scripts/install_openssl_359.sh
   ```
4. **Kiểm tra chạy xanh 100%:**
   ```bash
   cd signature-demo
   python3 cli.py doctor
   python3 prepare_vectors.py
   python3 test_cases.py
   python3 test_vectors.py
   ```
5. **Nếu muốn kiểm chứng trên Microsoft Word:** Mở `1150070040_NguyenPhuocThinh_BaoCaoCuoiMon.docx` trên Microsoft Word, kiểm tra viền đôi Trang 1, nhấn `Ctrl + A` rồi `F9` để đảm bảo số trang mục lục khớp với bộ dàn trang của Word, và kiểm tra tổng số trang vẫn `<= 45`.
