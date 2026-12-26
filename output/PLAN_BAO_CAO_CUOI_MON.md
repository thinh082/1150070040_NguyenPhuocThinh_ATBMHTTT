# KẾ HOẠCH VIẾT BÁO CÁO TIỂU LUẬN CUỐI MÔN

**Đề tài:** So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu
**Sinh viên:** Nguyễn Phước Thịnh, MSSV 1150070040, lớp 11_ĐH_TMĐT
**Trường:** Đại học Tài nguyên và Môi trường TP.HCM (HCMUNRE)
**GVHD:** ThS. Phạm Trọng Huỳnh
**Ngày lập kế hoạch:** 22/12/2026
**Sản phẩm:** một file `.docx`, 7 chương, mục tiêu **34 trang nội dung** (cho phép 25–38, không bao giờ quá 45)

Tài liệu này chỉ là kế hoạch. Khi lập, không sửa file `.py` hay `.pptx` nào.

## 0. Việc phải xử lý trước khi viết

Đây là các điểm phát hiện khi đối chiếu repo, xếp theo mức ảnh hưởng. Viết theo slide mà bỏ qua các điểm này sẽ dẫn đến câu sai trong báo cáo.

| # | Phát hiện | Cách xử lý trong báo cáo |
|---|---|---|
| 1 | **Ảnh `output/screenshots/` chưa đủ làm bằng chứng.** Cả 5 ảnh đều có khung cửa sổ trang trí giống nhau, giống ảnh dựng từ log hơn là ảnh chụp màn hình. Các thư mục kết quả ghi trong ảnh (`20261214T1637…`) và `demo_3_algorithms.sh` không có trong repo. | Chụp lại từ terminal thật và chép thư mục kết quả về. Nếu giữ ảnh cũ và xác nhận được chúng dựng từ log thật, chú thích là "ảnh trình bày lại từ log", không ghi "ảnh chụp màn hình". |
| 2 | **Độ ổn định chỉ đúng một phần.** Lần chạy `ubuntu-20261020-30` nhiễu hơn và đảo một số thứ hạng, ví dụ ký 1 KiB ở lượt 1: ECDSA 12,76 ms, RSA-PSS 11,84 ms, ML-DSA 10,52 ms. | Công bố ở mục 4.5 và 6.2. Chỉ nói "ổn định" cho các kết luận giữ được ở cả ba lần chạy Ubuntu (Bảng 4.5). |
| 3 | **p-value chưa hiệu chỉnh cho 18 phép so sánh.** Sau hiệu chỉnh Holm, ML-DSA so với ECDSA khi xác minh 64 KiB đổi từ p = 0,0092 thành p ≈ 0,055, không còn ý nghĩa ở mức 5%. | Báo cáo cả p gốc và p Holm. 12/18 so sánh còn ý nghĩa, thay vì 13/18. |
| 4 | **300 mẫu mỗi ô không hoàn toàn độc lập.** Chúng nằm trong 3 lượt, mỗi lượt dùng một cặp khóa. CI bootstrap hiện tại gộp mẫu nên có thể quá hẹp. | Nêu rõ ở 3.6 và 6.2, kèm trung bình từng lượt. |
| 5 | **Một số câu trên slide quá mạnh hoặc sai.** Slide 2 nói RSA/ECDSA "không còn đảm bảo an toàn"; slide 6 gọi đây là "thuật toán mật mã xác định". | Viết lại: chúng chưa bị phá bằng máy tính cổ điển ở tham số này, nhưng sẽ bị thuật toán Shor phá nếu có máy tính lượng tử đủ lớn. Cả ba cấu hình đều ký có yếu tố ngẫu nhiên. |
| 6 | **Nguồn gốc vector NIST chưa đầy đủ.** `manifest.json` ghi `source_commit` và `original_download_date` là `null`. | Tải lại từ một commit cố định (Phase 1). Nếu không làm được, khai báo ở 3.2 và 6.3; không tự điền ngày. |
| 7 | **Có khóa SSH riêng trong `signature-demo/work/ssh/id_ed25519`.** File bị `.gitignore` bỏ qua và chưa có trong lịch sử git, nhưng vẫn lọt nếu nén cả thư mục. | Làm theo mục 5.5. |
| 8 | **Chưa đo CPU/RAM của từng phép ký.** `YeuCau.txt` có yêu cầu lưu tài nguyên. | Khai báo ở Chương 6, hoặc đo bổ sung bằng script riêng ở Phase 1. |

**Đường dẫn đúng.** `key-sizes.csv` và `environment.json` không nằm ngay trong `results/ubuntu-20261018/`. Kế hoạch dùng các ký hiệu sau:

| Ký hiệu | Đường dẫn |
|---|---|
| `[BENCH]` | `signature-demo/results/ubuntu-20261018/benchmark/20261018T045835_931302Z/` |
| `[CASES]` | `signature-demo/results/ubuntu-20261018/test-cases/20261018T045819_172362Z/` |
| `[VEC]` | `signature-demo/results/ubuntu-20261018/vectors/20261018T045820_456221Z/` |
| `[STAT]` | `signature-demo/results/analysis_ubuntu_20261018/` |
| `[RUN2]` | `signature-demo/results/user-run-20261020-011839/` (1.620 mẫu) |
| `[RUN3]` | `signature-demo/results/ubuntu-20261020-30/20261020T013412_819065Z/` (1.620 mẫu) |

---

# PHẦN 1. QUY CHUẨN TRÌNH BÀY WORD

## 1.1. Định dạng

| Thành phần | Thiết lập |
|---|---|
| Khổ giấy | A4 dọc, 21 × 29,7 cm |
| Lề (đề xuất) | Trái 3 cm; phải 2 cm; trên 2,5 cm; dưới 2,5 cm |
| Nội dung | Times New Roman 13pt, giãn dòng 1.5, canh đều, thụt đầu dòng 1 cm, cách đoạn sau 6pt |
| Tên chương (Heading 1) | 14pt, đậm, IN HOA, canh giữa, sang trang mới |
| Mục 1.1 (Heading 2) | 13pt, đậm |
| Mục 1.1.1 (Heading 3) | 13pt, đậm nghiêng; không đánh số sâu hơn 3 cấp |
| Bảng | 11–12pt, giãn dòng 1.0, lặp hàng tiêu đề khi sang trang; tên bảng đặt **trên** |
| Hình | Canh giữa, rộng tối đa 16 cm, từ 200 dpi; tên hình đặt **dưới** |
| Công thức | Word Equation, đánh số theo chương, ví dụ (3.1) |
| Số liệu | Dấu phẩy thập phân, dấu chấm hàng nghìn, thống nhất cả trong hình |
| Số trang | Trang bìa không hiện số; phần đầu i, ii, iii; Chương 1 bắt đầu từ trang 1 |
| Trích dẫn | Kiểu IEEE [1], [2], theo thứ tự xuất hiện |

**Mức độ xác nhận.** Font 13pt và giãn dòng 1.5 lấy từ yêu cầu công việc. Kết quả tìm kiếm về [quy định trình bày khóa luận của một khoa thuộc HCMUNRE (2021)](https://hcmunre.edu.vn/upload/elfinder/Trang%20Khoa/Khoa%20Moi%20truong/QuyDinhTrinhBay_QuanLyTaiNguyenMoiTruong_LVTN_2021.docx) cho thấy Times New Roman, 14 cho tên chương và 13 cho nội dung, nhưng không tải được file để đọc trực tiếp. **Thông số lề ở trên là đề xuất, cần hỏi lại thầy hoặc lấy mẫu của khoa.**

## 1.2. Thứ tự các phần

1. Trang bìa: tên trường, khoa, logo, "BÁO CÁO TIỂU LUẬN CUỐI MÔN", tên đề tài, GVHD, họ tên, MSSV, lớp, địa điểm và thời gian.
2. Trang phụ bìa, lời cảm ơn, lời cam đoan (nêu nguồn dữ liệu và công cụ hỗ trợ đã dùng theo quy định của môn).
3. Mục lục, danh mục hình, danh mục bảng: tạo tự động từ Heading và Caption.
4. Danh mục từ viết tắt: ACVP, CI, CLI, DER, ECDSA, FIPS, ISIS, LBAA, ML-DSA, NIST, PEM, PKI, PQC, PSS, RFID, ROR, SPKI.
5. Chương 1 đến Chương 7.
6. Tài liệu tham khảo.
7. Phụ lục ngắn (nếu thầy cho phép): lệnh tái lập, checksum, ma trận đáp ứng yêu cầu.

Slide ghi lớp là "11TMDT", đề bài ghi "11_ĐH_TMĐT". Trang bìa dùng "11_ĐH_TMĐT" và cần thống nhất khi nộp.

## 1.3. Ngân sách trang

| Chương | Mục tiêu | Trần | Bảng | Hình |
|---|---:|---:|---:|---:|
| 1. Giới thiệu đề tài | 7 | 8 | 3 | 1 |
| 2. Mục tiêu nghiên cứu | 2 | 2 | 1 | 0 |
| 3. Dữ liệu và phương pháp | 8 | 9 | 4 | 2 |
| 4. Kết quả thực nghiệm | 9 | 10 | 5 | 5 |
| 5. Thảo luận | 4 | 4 | 2 | 0 |
| 6. Giới hạn nghiên cứu | 2 | 2 | 1 | 0 |
| 7. Kết luận | 2 | 2 | 0 | 0 |
| **Tổng Chương 1–7** | **34** | **37** | **16** | **8** |

Phần đầu, tài liệu tham khảo và phụ lục không tính vào 34 trang. Nếu vượt 37 trang, cắt theo thứ tự: ảnh terminal, bảng cấu hình chi tiết (chuyển sang phụ lục), phần nền thuật toán ở 1.2.

## 1.4. Văn phong

- Chương 1, 2, 5, 7 viết theo vấn đề nghiệp vụ: tài liệu cần toàn vẹn, thời gian lưu trữ dài, chi phí chuyển đổi. Không đưa tên hàm, tên file `.py` hay lệnh vào các chương này.
- Tên lệnh và tham số chỉ xuất hiện ở Chương 3, phần kiểm thử của Chương 4 và phụ lục.
- Mỗi đoạn kết quả gồm: con số, khoảng tin cậy, ý nghĩa thực tế. Mỗi bảng, hình đều được nhắc trong lời văn.
- Tách ba loại phát biểu: **đo được**, **suy luận** ("có thể do…"), **trích từ tài liệu** (kèm số trích dẫn).
- Thống nhất thuật ngữ: "ký", "xác minh", "chữ ký tách rời", "độ trễ toàn bộ lệnh OpenSSL".

---

# PHẦN 2. DÀN Ý CHI TIẾT 7 CHƯƠNG

## CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI (7 trang)

| Mục | Nội dung cần viết | Trang | Bằng chứng |
|---|---|---:|---|
| 1.1. Bối cảnh và tính cấp thiết | Chữ ký số bảo vệ toàn vẹn và nguồn gốc tài liệu. Tài liệu lưu nhiều năm chịu rủi ro khi thuật toán suy yếu. NIST ban hành FIPS 204 năm 2024. | 1 | [4], [5], [7], [T1] |
| 1.2. Ba họ thuật toán chữ ký | Mỗi họ một đoạn: cơ sở toán học, cách tạo chữ ký, trạng thái trước máy tính lượng tử. Bảng 1.1. | 1,25 | [2], [3], [6], [8], [T1]–[T3] |
| 1.3. Bài báo nền LBAA | Bài toán, phương pháp, dữ liệu, metric, kết quả; giải thích vì sao đây là nền chủ đề chứ không phải baseline số liệu. Bảng 1.2 nêu ≥ 5 hạn chế. | 2 | `tyaf004.pdf`; `Context/*.md`; Phần 4.1–4.2 |
| 1.4. Tổng quan nghiên cứu liên quan | So sánh theo ba nhóm: hiệu năng chữ ký hậu lượng tử, triển khai trong giao thức, phương pháp benchmark. Bảng 1.3. | 1,5 | Phần 4.3 |
| 1.5. Khoảng trống và câu hỏi nghiên cứu | Khoảng trống giới hạn trong tài liệu đã khảo sát, không viết "chưa ai làm". Ba câu hỏi CH1–CH3. | 0,75 | Slide 4 |
| 1.6. Phạm vi và đóng góp | Chữ ký tách rời trên byte của file; không PKI, không nhúng PDF, không tái lập LBAA. Đóng góp: nguyên mẫu, bộ kiểm thử, bộ đo có thống kê. | 0,5 | `README.md`, `SOURCES.md` |

**Câu hỏi nghiên cứu**

- **CH1 (độ đúng):** Nguyên mẫu có cho kết quả đúng kỳ vọng trên 24 ca đúng/sai và 45 vector ML-DSA đã chọn không?
- **CH2 (hiệu năng):** Độ trễ ký và xác minh của ML-DSA-44 so với RSA-3072-PSS và ECDSA P-256 thay đổi thế nào khi file tăng từ 1 KiB lên 1 MiB?
- **CH3 (kích thước):** Khóa và chữ ký ML-DSA-44 lớn hơn bao nhiêu lần, và ảnh hưởng gì tới lưu trữ tài liệu?

## CHƯƠNG 2: MỤC TIÊU NGHIÊN CỨU (2 trang)

| Mục | Nội dung cần viết | Trang | Bằng chứng |
|---|---|---:|---|
| 2.1. Mục tiêu tổng quát | Một đoạn: xây dựng và đánh giá nguyên mẫu ký tài liệu với ba họ thuật toán trong cùng điều kiện. | 0,25 | `YeuCau.txt` |
| 2.2. Mục tiêu cụ thể | MT1 hệ thống ký và đổi thuật toán; MT2 kiểm thử độ đúng; MT3 đo và kiểm định; MT4 khả năng tái lập. | 0,5 | Slide 5; `CRYPTO_AGILITY.md` |
| 2.3. Giả thuyết | Xem bên dưới. | 0,5 | `[STAT]stats_summary.json` |
| 2.4. Đối tượng và tiêu chí đánh giá | Bảng 2.1: câu hỏi → giả thuyết → metric → tiêu chí → nơi trả lời. | 0,75 | `config.py` |

- **H1:** Mọi ca kiểm thử cho kết quả đúng kỳ vọng; không có nhận nhầm hay từ chối nhầm trên 45 vector.
- **H2a:** Có khác biệt về độ trễ ký giữa các thuật toán ở cùng cỡ file.
- **H2b:** Chênh lệch của ML-DSA-44 so với hai thuật toán cổ điển thay đổi theo cỡ file.
- **H3:** Khóa công khai và chữ ký ML-DSA-44 lớn hơn RSA-3072 và ECDSA P-256.

Repo không có bằng chứng các giả thuyết được đăng ký trước khi đo. Gọi chúng là "giả thuyết đánh giá", không viết "đã đăng ký trước".

## CHƯƠNG 3: DỮ LIỆU VÀ PHƯƠNG PHÁP (8 trang)

| Mục | Nội dung cần viết | Trang | Bằng chứng |
|---|---|---:|---|
| 3.1. Quy trình nghiên cứu | Sơ đồ: chuẩn bị dữ liệu → kiểm thử → đo → thống kê. Hình 3.1. | 0,75 | `README.md` |
| 3.2. Vector kiểm thử NIST | 180 vector, 12 nhóm, 0 trùng. Chọn 45 vector external/pure (tgId 1, 3, 5; mỗi bộ ML-DSA-44/65/87 có 15); 9 hợp lệ, 36 không hợp lệ; 135 bỏ qua. Nêu checksum, điều khoản và nguồn gốc còn thiếu. Bảng 3.1. | 1,25 | `[VEC]summary.json`, `vectors.csv`, `data-manifest.json`; `NIST-NOTICE.txt` |
| 3.3. Tập tài liệu đo | Ba file tổng hợp 1 KiB, 64 KiB, 1 MiB; seed 2026; loại trùng bằng SHA-256. Không có học máy nên không chia train/test; thay vào đó đáp án chỉ được đối chiếu sau khi xác minh. | 0,5 | `[BENCH]environment.json` |
| 3.4. Nguyên mẫu và crypto-agility | Luồng sinh khóa, ký, xác minh; cấu hình khóa chặt, không tự đổi thuật toán. Bảng 3.2, Hình 3.2. | 1,25 | `config.py`, `crypto.py`, `cli.py`, `CRYPTO_AGILITY.md` |
| 3.5. Mô hình đe dọa và ca kiểm thử | Kẻ tấn công sửa được tài liệu, chữ ký hoặc tráo khóa; khóa riêng không lộ; khóa công khai đúng được xác thực trước. 8 ca × 3 thuật toán. Bảng 3.3. | 1 | `CRYPTO_AGILITY.md`, `test_cases.py` |
| 3.6. Thiết kế phép đo | Xem khung bên dưới. Bảng 3.4 về môi trường. | 1,5 | `benchmark.py`; `[BENCH]environment.json` |
| 3.7. Phương pháp thống kê | Mean, median, SD, IQR, P95; bootstrap 2.000 lần cho CI 95%; permutation 5.000 lần; hiệu chỉnh Holm cho 18 so sánh. Công thức 3.1–3.3. | 1,25 | `analyze_results.py`; [20]–[22] |
| 3.8. Đạo đức và tái lập | Chỉ dùng dữ liệu công khai và máy ảo của nhóm; các bước chạy lại chuyển sang phụ lục. | 0,5 | `TESTING.md`, `SOURCES.md` |

**Nội dung bắt buộc ở 3.6**

- 3 lượt × 100 lần × 3 thuật toán × 3 cỡ × 2 thao tác = **5.400 mẫu**, 0 lỗi, không loại mẫu nào.
- Môi trường: Ubuntu 24.04, Python 3.12.3, OpenSSL 3.5.9, VMware, 2 vCPU, RAM khoảng 4 GiB, CPU máy chủ AMD Ryzen 5 5500U.
- Phạm vi đo: **toàn bộ lệnh OpenSSL CLI**, gồm tạo tiến trình, nạp khóa, đọc file, tính toán và ghi chữ ký. Không gồm sinh khóa, chuẩn bị dữ liệu, 3 lần làm nóng và ghi CSV.
- Thứ tự 9 khối (thuật toán × cỡ file) được trộn theo seed trong từng lượt. Trong mỗi khối, 100 lần chạy liền nhau, ký rồi xác minh. Không viết là "trộn từng mẫu".
- Mỗi thuật toán dùng một cặp khóa mới cho mỗi lượt. Không ghim CPU, không cố định xung nhịp.

**Công thức**

- (3.1) Hiệu trung bình: Δ = x̄_A − x̄_B; Δ < 0 nghĩa là A nhanh hơn.
- (3.2) p = (b + 1)/(B + 1), B = 5.000. Giá trị nhỏ nhất đạt được là 1/5.001 ≈ 0,0002, vì vậy ghi "p ≈ 0,0002 (mức nhỏ nhất của phép thử)", không ghi "p = 0".
- (3.3) Hiệu chỉnh Holm trên m = 18 so sánh.
- P95 trong `summary.csv` dùng nearest-rank, còn `stats_summary.json` dùng nội suy của NumPy. Báo cáo dùng thống nhất nguồn `stats_summary.json`.

## CHƯƠNG 4: KẾT QUẢ THỰC NGHIỆM (9 trang)

Chương này chỉ trình bày số đo; giải thích nguyên nhân để ở Chương 5.

| Mục | Nội dung cần viết | Trang | Bằng chứng |
|---|---|---:|---|
| 4.1. Độ đúng và tình huống lỗi (CH1) | 24/24 ca khớp kỳ vọng; 45/45 vector đạt; 0 nhận nhầm, 0 từ chối nhầm. Bảng 4.1, Hình 4.1. | 2 | `[CASES]cases.csv`; `[VEC]summary.json` |
| 4.2. Độ trễ ký và xác minh (CH2) | 18 ô kết quả, mỗi ô n = 300, kèm CI. Bảng 4.2, Hình 4.2. | 2 | `[STAT]stats_summary.json` → `summary_cells` |
| 4.3. Kiểm định khác biệt (CH2) | Δ, CI, p gốc, p Holm. Bảng 4.3, Hình 4.3. | 1,5 | `pairwise_tests`; p Holm tính mới |
| 4.4. Kích thước khóa và chữ ký (CH3) | Phân biệt PEM và DER, khóa thô không được đo. Bảng 4.4, Hình 4.4. | 1,25 | `[BENCH]key-sizes.csv`; `signature_bytes` |
| 4.5. Độ ổn định và độ nhạy | Ba lượt của lần chính; đối chiếu với `[RUN2]`, `[RUN3]`, không gộp vào 5.400 mẫu. Bảng 4.5, Hình 4.5. | 1,75 | `round_stats`; `raw.csv` của `[RUN2]`, `[RUN3]` |
| 4.6. Tóm tắt trả lời câu hỏi | Ba câu, mỗi câu trả lời một CH và giả thuyết tương ứng. | 0,5 | Bảng 4.1–4.5 |

**Ca file rỗng ở 4.1.** Trong 24 ca, ca file 0 byte với ML-DSA có kỳ vọng là *báo lỗi có kiểm soát*. Viết đúng như sau: "24/24 ca khớp hành vi kỳ vọng, trong đó ML-DSA với tài liệu 0 byte không ký được qua lệnh `pkeyutl` của nguyên mẫu và được báo lỗi rõ ràng. Đây là giới hạn của công cụ, không phải của thuật toán ML-DSA." Không viết "ML-DSA ký được mọi loại tài liệu".

**Số liệu chốt cho 4.2 (ms, mean [CI 95%])**

| Cỡ | Thuật toán | Ký | Xác minh |
|---|---|---|---|
| 1 KiB | RSA-PSS | 9,234 [9,165; 9,303] | 5,774 [5,713; 5,836] |
| 1 KiB | ECDSA | 6,778 [6,720; 6,840] | 5,798 [5,723; 5,875] |
| 1 KiB | ML-DSA-44 | 7,446 [7,362; 7,527] | 5,726 [5,660; 5,795] |
| 64 KiB | RSA-PSS | 9,155 [9,106; 9,205] | 5,846 [5,780; 5,917] |
| 64 KiB | ECDSA | 6,866 [6,800; 6,934] | 5,864 [5,799; 5,927] |
| 64 KiB | ML-DSA-44 | 7,753 [7,680; 7,833] | 5,987 [5,926; 6,048] |
| 1 MiB | RSA-PSS | 10,282 [10,140; 10,440] | 6,784 [6,676; 6,899] |
| 1 MiB | ECDSA | 7,740 [7,667; 7,815] | 6,724 [6,647; 6,803] |
| 1 MiB | ML-DSA-44 | 11,347 [11,244; 11,461] | 9,627 [9,528; 9,735] |

**Số liệu chốt cho 4.3 (Δ = ML-DSA-44 trừ thuật toán đối chiếu)**

| Cỡ | Thao tác | So với | Δ ms [CI 95%] | p gốc | p Holm |
|---|---|---|---|---:|---:|
| 1 KiB | Ký | RSA-PSS | −1,788 [−1,889; −1,686] | 0,0002 | 0,0036 |
| 1 KiB | Ký | ECDSA | +0,668 [0,567; 0,772] | 0,0002 | 0,0036 |
| 1 KiB | Xác minh | RSA-PSS | −0,048 [−0,142; 0,044] | 0,304 | 1,000 |
| 1 KiB | Xác minh | ECDSA | −0,072 [−0,174; 0,027] | 0,177 | 0,885 |
| 64 KiB | Ký | RSA-PSS | −1,402 [−1,498; −1,314] | 0,0002 | 0,0036 |
| 64 KiB | Ký | ECDSA | +0,887 [0,781; 0,990] | 0,0002 | 0,0036 |
| 64 KiB | Xác minh | RSA-PSS | +0,140 [0,047; 0,231] | 0,0020 | 0,014 |
| 64 KiB | Xác minh | ECDSA | +0,123 [0,033; 0,214] | 0,0092 | **0,055** |
| 1 MiB | Ký | RSA-PSS | +1,064 [0,870; 1,240] | 0,0002 | 0,0036 |
| 1 MiB | Ký | ECDSA | +3,607 [3,477; 3,736] | 0,0002 | 0,0036 |
| 1 MiB | Xác minh | RSA-PSS | +2,843 [2,690; 2,994] | 0,0002 | 0,0036 |
| 1 MiB | Xác minh | ECDSA | +2,903 [2,774; 3,038] | 0,0002 | 0,0036 |

Sáu so sánh RSA-PSS với ECDSA: cả ba phép ký có p Holm 0,0036; cả ba phép xác minh không khác biệt có ý nghĩa. Khi p không có ý nghĩa, viết "chưa phát hiện khác biệt", không viết "bằng nhau".

**Số liệu chốt cho 4.4 (byte)**

| Thành phần | ECDSA P-256 | RSA-3072 | ML-DSA-44 | ML-DSA/ECDSA | ML-DSA/RSA |
|---|---:|---:|---:|---:|---:|
| Khóa riêng PEM | 241 | 2.484 | 3.613 | 15,0 | 1,5 |
| Khóa công khai PEM | 178 | 625 | 1.860 | 10,4 | 3,0 |
| Khóa riêng DER | 121 | 1.766–1.768 | 2.626 | 21,7 | 1,5 |
| Khóa công khai SPKI DER | 91 | 422 | 1.334 | 14,7 | 3,2 |
| Chữ ký | 70–72 (TB 70,96) | 384 | 2.420 | 34,1 | 6,3 |

**Kiểm tra độ nhạy cho 4.5** (so trung bình từng lượt, 9 lượt thuộc 3 lần chạy Ubuntu)

| Kết luận | Lần chính | `[RUN2]` | `[RUN3]` |
|---|---|---|---|
| ML-DSA xác minh chậm nhất ở 1 MiB | 3/3 | 3/3 | 3/3 |
| ML-DSA ký chậm hơn ECDSA ở 1 MiB | 3/3 | 3/3 | 3/3 |
| ML-DSA ký nhanh hơn RSA-PSS ở 1 KiB và 64 KiB | 3/3 | 3/3 | 3/3 |
| ML-DSA ký chậm hơn RSA-PSS ở 1 MiB | 3/3 | 3/3 | 2/3 |
| ECDSA ký nhanh hơn ML-DSA ở 1 KiB | 3/3 | 3/3 | 1/3 |

Ba dòng đầu là kết luận chắc nhất của báo cáo. Hai dòng cuối phải kèm điều kiện "trong lần đo chính".

## CHƯƠNG 5: THẢO LUẬN (4 trang)

| Mục | Nội dung cần viết | Trang | Bằng chứng |
|---|---|---:|---|
| 5.1. Diễn giải kết quả | Ở file nhỏ, chi phí tạo tiến trình và I/O có thể che phần lớn khác biệt khi xác minh. Ở 1 MiB, ML-DSA tăng mạnh hơn. Giả thuyết: SHAKE256 trong ML-DSA không được tăng tốc như SHA-256, vì CPU có tập lệnh `sha_ni`. **Chưa đo riêng nên chỉ viết "có thể do".** | 1 | Bảng 4.2, 4.3; cờ CPU trong `[BENCH]environment.json` |
| 5.2. Ý nghĩa cho chữ ký tài liệu | Chữ ký 2.420 byte rất nhỏ so với file 1 MiB (khoảng 0,23%), nhưng lớn hơn cả file 1 KiB. Với 1 triệu chữ ký: khoảng 2,42 GB, so với 0,384 GB và 0,071 GB (tính toán, không phải đo). Bảng 5.1. | 1 | Bảng 4.4 |
| 5.3. Khuyến nghị chuyển đổi | Theo ba tình huống: tài liệu lưu dài hạn, tài liệu ngắn hạn, tài liệu lớn. Crypto-agility là điều kiện để chuyển dần. | 0,75 | `CRYPTO_AGILITY.md`; [9], [T4] |
| 5.4. Đối chiếu bài nền và nghiên cứu liên quan | Bảng 5.2 ánh xạ với `tyaf004`. So xu hướng với các bài benchmark khác, không so trực tiếp số ms vì khác máy và khác phạm vi đo. | 1 | `SOURCES.md`; Phần 4 |
| 5.5. Phân tích lỗi | Phân biệt "chữ ký không hợp lệ" với "lỗi xử lý"; ý nghĩa khi vận hành. | 0,25 | `[CASES]cases.csv` |

**Lưu ý lập luận.** Không kết luận "ML-DSA chậm" hay "nhanh" chung chung; luôn kèm cỡ file, thao tác và phạm vi đo. RSA-3072 và P-256 thường được xếp ở mức an toàn cổ điển khoảng 128 bit, còn ML-DSA-44 thuộc nhóm an toàn 2 của NIST; không viết ba cấu hình "an toàn tương đương".

## CHƯƠNG 6: GIỚI HẠN NGHIÊN CỨU (2 trang)

| Mục | Nội dung cần viết | Trang |
|---|---|---:|
| 6.1. Giới hạn phép đo | Đo toàn bộ lệnh CLI, không phải lõi C thuần; máy ảo VMware, không ghim CPU; bộ đệm file đã nóng; chưa đo sinh khóa, CPU, RAM. | 0,5 |
| 6.2. Giới hạn thống kê | Mẫu lồng trong 3 lượt và 3 cặp khóa; CI có thể hẹp hơn thực tế; lần chạy phụ đảo một số thứ hạng; chỉ một máy. | 0,5 |
| 6.3. Giới hạn kiểm thử và dữ liệu | 45/180 vector, chỉ chế độ external/pure; chưa có vector chuẩn cho RSA-PSS và ECDSA; không phải chứng nhận NIST; nguồn commit của vector; file 0 byte. | 0,5 |
| 6.4. Giới hạn hệ thống và so sánh | Chỉ đo tốc độ ML-DSA-44; không PKI; chữ ký không mang metadata thuật toán; tài liệu tổng hợp; **không tái lập và không tuyên bố vượt `tyaf004`**. | 0,5 |

Bảng 6.1 có bốn cột: giới hạn, ảnh hưởng tới kết luận, biện pháp đã làm, hướng khắc phục.

## CHƯƠNG 7: KẾT LUẬN (2 trang)

| Mục | Nội dung cần viết | Trang |
|---|---|---:|
| 7.1. Kết quả đạt được | Trả lời CH1–CH3, mỗi câu một đoạn có con số chính. | 0,75 |
| 7.2. Đóng góp | Nguyên mẫu chung cho ba họ; bộ kiểm thử đúng/sai và vector; bộ đo 5.400 mẫu có CI, hiệu chỉnh đa so sánh và kiểm tra độ nhạy. | 0,5 |
| 7.3. Hướng phát triển | Gói chữ ký có gắn thuật toán để chống hạ cấp; đo ML-DSA-65/87; phương án băm trước; đo trong tiến trình; tài liệu PDF thật; container khóa phiên bản. | 0,75 |

Không đưa số liệu mới vào Chương 7. Không dùng "chứng minh an toàn", "vượt trội hoàn toàn", "đúng 100%" mà không nêu phạm vi kiểm thử.

## TÀI LIỆU THAM KHẢO

Từ 15 mục trở lên, trong đó ≥ 10 bài khoa học có DOI đã kiểm tra. Chuẩn, RFC, tài liệu OpenSSL và kho ACVP xếp riêng, **không tính** vào 10 bài.

---

# PHẦN 3. DANH MỤC BẢNG VÀ HÌNH

## 3.1. Bảng (16)

| Bảng | Tên | Nguồn | Việc cần làm |
|---|---|---|---|
| 1.1 | Đặc điểm ba họ thuật toán | [2], [3], [8], [T1]–[T3] | Soạn mới |
| 1.2 | Hạn chế của bài nền LBAA và cách đề tài xử lý | `tyaf004.pdf`; Phần 4.2 | Soạn mới |
| 1.3 | Tổng hợp nghiên cứu liên quan | Phần 4.3 | Soạn sau khi đọc bài |
| 2.1 | Câu hỏi, giả thuyết, metric, tiêu chí | Chương 2 | Soạn mới |
| 3.1 | Thống kê bộ vector NIST | `[VEC]summary.json`, `vectors.csv` | Trích số |
| 3.2 | Cấu hình ba thuật toán | `config.py` | Chuyển thành lời |
| 3.3 | Tám ca kiểm thử và kết quả mong đợi | `test_cases.py`, `[CASES]cases.csv` | Soạn mới |
| 3.4 | Môi trường và tham số thí nghiệm | `[BENCH]environment.json` | Trích số |
| 4.1 | Kết quả 24 ca và 45 vector | `[CASES]cases.csv`, `[VEC]summary.json` | Theo slide 14, sửa ghi chú file rỗng |
| 4.2 | Độ trễ ký và xác minh | `[STAT]stats_summary.json` | Trích số; thêm median, P95 |
| 4.3 | Chênh lệch và kiểm định | `pairwise_tests` | Thêm cột p Holm |
| 4.4 | Kích thước khóa và chữ ký | `[BENCH]key-sizes.csv` | Thêm cột tỷ lệ |
| 4.5 | Kiểm tra độ nhạy qua ba lần chạy | `[BENCH]`, `[RUN2]`, `[RUN3]` | Soạn mới từ `raw.csv` |
| 5.1 | Đánh đổi và khuyến nghị theo tình huống | Bảng 4.2–4.4 | Mở rộng slide 15 |
| 5.2 | Ánh xạ kết quả với bài nền | `SOURCES.md` | Mở rộng |
| 6.1 | Giới hạn và ảnh hưởng | Chương 6 | Soạn mới |

## 3.2. Hình (8)

| Hình | Tên | Nguồn | Việc cần làm |
|---|---|---|---|
| 1.1 | Luồng xác thực của LBAA | `output/luu-do-lbaa.drawio`; hình 3 của bài | Vẽ lại đơn giản, ghi "phỏng theo [1]" (bài gốc CC BY 4.0) |
| 3.1 | Quy trình nghiên cứu | — | **Vẽ mới** |
| 3.2 | Luồng ký, xác minh và lớp chọn thuật toán | Slide 7 | **Vẽ mới** từ nội dung slide |
| 4.1 | Kết quả chạy kiểm thử trên Ubuntu | `02_test_cases_24.png`, `03_test_vectors_nist.png` | Chụp lại (mục 0, điểm 1) |
| 4.2 | Độ trễ theo cỡ file, kèm CI | Slide 10; `summary_cells` | Vẽ lại từ JSON, hai ô: ký và xác minh |
| 4.3 | Chênh lệch trung bình và CI 95% | `[STAT]ci_forest_plot.png` | Vẽ lại: dùng p Holm, dấu phẩy thập phân |
| 4.4 | Kích thước khóa và chữ ký | `key-sizes.csv` | Vẽ cột ngang, ghi số trên cột |
| 4.5 | Phân bố độ trễ theo lượt | `[STAT]round_boxplot.png` | **Vẽ lại:** hình cũ cắt trục ở 16 ms trong khi có mẫu tới 18,404 ms |

Script vẽ mới đặt trong thư mục riêng như `output/report/scripts/`, không sửa `make_charts.py`. Ba ảnh terminal còn lại (01, 04, 05) chỉ dùng cho phụ lục; ảnh 05 là lần chạy nhanh 10 lần × 1 lượt, **không phải** nguồn của 5.400 mẫu.

---

# PHẦN 4. BÀI NỀN VÀ KHẢO SÁT TÀI LIỆU

## 4.1. Phiếu tái lập bài nền

| Mục | Nội dung |
|---|---|
| Bài báo | Fathenojavan, Moeini, Haj Seyyed Javadi. *A post-quantum lattice-based lightweight anonymous authentication scheme for IoT*. Journal of Cybersecurity, 11(1), 2025, tyaf004. DOI 10.1093/cybsec/tyaf004 |
| Bài toán | Xác thực hai chiều, ẩn danh cho thẻ RFID, hướng tới kháng lượng tử |
| Giả định | Cơ quan đăng ký tin cậy; máy chủ bán tin cậy; kênh đăng ký an toàn; độ khó ISIS |
| Phương pháp | Phép nhân ma trận–vector và hàm băm; phân tích phi hình thức, Scyther, mô hình ROR |
| Dữ liệu | Không có dataset thực nghiệm |
| Metric | Bảng tính chất bảo mật (Table 3) và số phép toán (Table 4) |
| Kết quả chính | Các claim Scyther báo "OK"; thẻ tốn 2R + 2H + 1M + 2S |
| Phần tái lập trong đề tài | **Không tái lập giao thức.** Chỉ kế thừa hướng mật mã lưới và khoảng trống về đo đạc |

`Scyther/LBAA_test_hash.spdl` tự ghi rõ chưa kiểm tra Gamma và Lambda; `MoPhongLBAA/` là bài tập mô phỏng. Không trình bày hai phần này như đã tái lập LBAA.

## 4.2. Hạn chế cần trích xuất (8, yêu cầu ≥ 5)

Các điểm dưới đây là nhận xét khi đọc bài gốc. Trước khi đưa vào báo cáo, mở lại đúng trang PDF để kiểm tra. Dùng giọng "bài báo chưa nêu", "cách mô tả chưa nhất quán".

| # | Hạn chế hoặc điểm cần tái lập | Vị trí | Đề tài làm gì |
|---|---|---|---|
| 1 | Không cho giá trị cụ thể của n, m, q và hàm băm, nên không xác định được mức an toàn hay kích thước thông điệp | tr. 2–4 | Cố định và công bố toàn bộ tham số |
| 2 | Chỉ đếm số phép toán, không có thời gian, bộ nhớ hay năng lượng trên thiết bị | Table 4, tr. 7 | Đo độ trễ thật, 5.400 mẫu |
| 3 | Không báo cáo kích thước khóa, dữ liệu lưu trên thẻ và chi phí truyền thông dù gọi là "nhẹ" | tr. 7–8 | Đo kích thước khóa và chữ ký |
| 4 | Khóa phiên mô tả chưa nhất quán: phần lời dùng λ, giá trị được gửi qua kênh công khai; Algorithm 3 lại ghi khóa phiên là ϕ″ | tr. 4 | Nêu là điểm cần làm rõ; ngoài phạm vi thực nghiệm |
| 5 | Kích thước và ký hiệu không khớp: x_T là m×1 ở Table 1 nhưng n×1 ở phần đăng ký; S₁ = s₁ ở Algorithm 1 nhưng s₁A ở phần lời; r₂ lúc là vector, lúc thuộc Z_q | Table 1; tr. 3–5 | Nêu là trở ngại khi tái lập |
| 6 | Các claim Scyther liệt kê chỉ là `Secret`, một claim lặp psi; không thấy claim xác thực như Niagree, Nisynch; không kèm mã mô hình | tr. 5–6 | Công bố mã kiểm thử và vector |
| 7 | Chặn lợi thế trong phần ROR chứa số hạng 1/2, nên khó dùng để kết luận lợi thế là không đáng kể | công thức (5), (19) | Không đánh giá lại chứng minh; chỉ nêu |
| 8 | Không thấy mã nguồn, cấu hình hay hướng dẫn chạy lại; so sánh "chi phí thấp nhất" dựa trên giả định các phép toán có thời gian gần như nhau | tr. 7–8 | Cung cấp README, log, checksum, môi trường |

Trong Bảng 1.2 dùng hạn chế 1, 2, 3, 6, 8 làm nhóm chính vì chúng nối trực tiếp với đóng góp của đề tài. Hạn chế 4, 5, 7 trình bày ngắn, vì cần kiến thức chứng minh mật mã để bảo vệ khi thầy hỏi.

## 4.3. Danh sách bài báo ứng viên

Ngày 22/12/2026, metadata của 22 DOI dưới đây (tên, tác giả, nơi đăng, năm) đã được tra và khớp qua Crossref (DOI cũ 10.13154 của bài [8] chuyển hướng sang DOI 10.46586 trong bảng). **Chưa kiểm tra bằng cách bấm từng liên kết trên trình duyệt, và mới đọc toàn văn bài [1].** Không mô tả kết quả của các bài khác khi chưa mở và đọc.

| # | Bài | DOI | Dùng ở |
|---|---|---|---|
| 1 | Fathenojavan và cs. (2025), J. Cybersecurity | 10.1093/cybsec/tyaf004 | 1.3, 5.4 |
| 2 | Rivest, Shamir, Adleman (1978), Commun. ACM | 10.1145/359340.359342 | 1.2 |
| 3 | Johnson, Menezes, Vanstone (2001), ECDSA, Int. J. Inf. Security | 10.1007/s102070100002 | 1.2 |
| 4 | Shor (1997), SIAM J. Computing | 10.1137/S0097539795293172 | 1.1 |
| 5 | Bernstein, Lange (2017), Post-quantum cryptography, Nature | 10.1038/nature23461 | 1.1 |
| 6 | Bellare, Rogaway (1996), Exact Security of Digital Signatures, LNCS | 10.1007/3-540-68339-9_34 | 1.2 |
| 7 | Mosca (2018), Cybersecurity in an Era with Quantum Computers, IEEE S&P | 10.1109/MSP.2018.3761723 | 1.1 |
| 8 | Ducas và cs. (2018), CRYSTALS-Dilithium, IACR TCHES | 10.46586/tches.v2018.i1.238-268 | 1.2 |
| 9 | Sikeridis và cs. (2020), Post-Quantum Authentication in TLS 1.3, NDSS | 10.14722/ndss.2020.24203 | 1.4, 5.3 |
| 10 | Paquin, Stebila, Tamvada (2020), Benchmarking PQC in TLS, LNCS | 10.1007/978-3-030-44223-1_5 | 1.4 |
| 11 | Raavi và cs. (2021), Post-quantum Signature Algorithms, LNCS | 10.1007/978-3-030-78375-4_17 | 1.4, 5.4 |
| 12 | Dziechciarz, Niemiec (2024), Efficiency Analysis of NIST-Standardized PQC for Digital Signatures, Electronics | 10.3390/electronics14010070 | 1.4, 5.4 |
| 13 | Septien-Hernandez và cs. (2022), PQC for IoT, Sensors (có bản đính chính, cần đọc kèm) | 10.3390/s22020489 | 1.4 |
| 14 | Peikert (2016), A Decade of Lattice Cryptography | 10.1561/0400000074 | 1.2 |
| 15 | Akleylek, Soysaldı (2022), J. Inf. Security and Applications | 10.1016/j.jisa.2021.103053 | 1.3 |
| 16 | Kumar và cs. (2022), Securing the future IoT with PQC | 10.1002/spy2.200 | 1.4 |
| 17 | Ajtai (1996), STOC | 10.1145/237814.237838 | 1.2 |
| 18 | Cremers (2008), The Scyther Tool, LNCS | 10.1007/978-3-540-70545-1_38 | 1.3 |
| 19 | Le, Pham, Le (2024), Scyther và Tamarin, JTE | 10.54644/jte.2024.1523 | 1.3 |
| 20 | Georges, Buytaert, Eeckhout (2007), Statistically rigorous Java performance evaluation, OOPSLA | 10.1145/1297027.1297033 | 3.7 |
| 21 | Kalibera, Jones (2013), Rigorous benchmarking in reasonable time, ISMM | 10.1145/2464157.2464160 | 3.6, 6.2 |
| 22 | Efron (1979), Bootstrap Methods, Annals of Statistics | 10.1214/aos/1176344552 | 3.7 |

**Bộ lõi nên đọc kỹ (12 bài):** 1, 3, 4, 5, 8, 9, 10, 11, 12, 13, 20, 21. Bộ này đã đủ yêu cầu ≥ 10 bài ngay cả khi loại hai bài.

**Nguồn kỹ thuật, không tính vào 10 bài**

| Ký hiệu | Nguồn |
|---|---|
| T1 | NIST FIPS 204 (2024), DOI 10.6028/NIST.FIPS.204 |
| T2 | NIST FIPS 186-5 (2023), DOI 10.6028/NIST.FIPS.186-5 |
| T3 | RFC 8017, PKCS #1 v2.2, DOI 10.17487/RFC8017 |
| T4 | RFC 7696, Cryptographic Algorithm Agility, DOI 10.17487/RFC7696 |
| T5 | NIST ACVP-Server, bộ `ML-DSA-sigVer-FIPS204` (URL và commit) |
| T6 | Tài liệu OpenSSL 3.5: `openssl-pkeyutl`, `EVP_SIGNATURE-ML-DSA` |

Hiệu chỉnh Holm cần thêm một nguồn thống kê; tra và xác minh theo đúng quy trình dưới đây trước khi trích.

## 4.4. Quy trình xác minh DOI

Áp dụng cho **từng** tài liệu và lưu vào `output/report/doi-check.csv` (cột: số, DOI, tên theo Crossref, URL đích, ngày kiểm tra, đã đọc, kết luận).

- [ ] Tìm bài ở trang nhà xuất bản, Crossref Search hoặc Google Scholar. Không lấy DOI do AI gợi ý mà chưa tra.
- [ ] Mở `https://api.crossref.org/works/<DOI>`; so tên bài, tác giả, năm, nơi đăng. Nếu Crossref báo 404, kiểm tra `https://doi.org/doiRA/<DOI>` vì DOI có thể thuộc cơ quan khác.
- [ ] Bấm `https://doi.org/<DOI>` trên trình duyệt; trang đích phải đúng bài.
- [ ] Loại nguồn arXiv: DOI bắt đầu `10.48550`, đường dẫn `arxiv.org`, chữ "arXiv preprint". Loại cả preprint khác (`posted-content` trên Crossref, IACR ePrint, TechRxiv).
- [ ] Bài nền trích một nguồn arXiv (tài liệu số 3 của bài). Không chép lại nguồn này vào danh mục.
- [ ] Kiểm tra bài có bị rút hoặc đính chính không.
- [ ] Đọc ít nhất tóm tắt, phương pháp và kết quả; ghi trang chứa ý được trích.
- [ ] Trong Word, DOI là liên kết bấm được; thử lại toàn bộ trên file PDF xuất cuối cùng.

---

# PHẦN 5. LỘ TRÌNH THỰC HIỆN

Chưa có hạn nộp trong tài liệu nguồn, nên lộ trình xếp theo thứ tự phụ thuộc và điều kiện hoàn thành.

## 5.1. Phase 1: Khóa bằng chứng

1. Hỏi thầy hoặc khoa: mẫu bìa, lề, kiểu trích dẫn, phụ lục có tính trang không.
2. Sao lưu `results/` và ghi checksum của `[BENCH]raw.csv`. Không sửa, không lọc mẫu.
3. Tạo `output/report/` chứa script, hình, bảng và bản nháp.
4. Tính p Holm, bảng độ nhạy; vẽ lại Hình 4.2–4.5 bằng script mới.
5. Chụp lại terminal thật cho Hình 4.1 và chép thư mục kết quả tương ứng về.
6. Tải lại vector từ commit cố định bằng `prepare_vectors.py --download --commit <SHA> --data-dir <thư mục mới>`, rồi chạy lại `test_vectors.py`. File này đang có thay đổi chưa commit nên cần chạy thử trước.
7. *Tùy chọn, nên làm nếu còn thời gian:* thêm một biến thể thực nghiệm trong script riêng, ví dụ đo ML-DSA-65, hoặc `openssl speed` để kiểm tra giả thuyết ở 5.1. Kết quả để thành bảng riêng, không trộn với 5.400 mẫu.

**Xong khi:** mỗi số dự kiến trong báo cáo truy được về một file; các điểm 1, 3, 6 ở mục 0 đã xử lý hoặc có câu khai báo.

**Về yêu cầu "baseline và ít nhất một biến thể".** Baseline là RSA-PSS và ECDSA. Phân tích bổ sung hiện có gồm ảnh hưởng cỡ file, kiểm định có hiệu chỉnh và kiểm tra độ nhạy. Nếu thầy yêu cầu biến thể về thuật toán, bước 7 trở thành bắt buộc.

## 5.2. Phase 2: Đọc tài liệu và viết phần lõi

1. Hoàn tất `doi-check.csv` và đọc 12 bài lõi, mỗi bài ghi 5–7 dòng.
2. Viết theo thứ tự **Chương 3 → Chương 4 → Chương 2**, vì số liệu đã có.
3. Viết Chương 1, dùng ghi chú đọc bài cho 1.3 và 1.4.

**Xong khi:** Chương 1–4 có đủ bảng và hình, dài 24–29 trang.

## 5.3. Phase 3: Thảo luận và hoàn thiện Word

1. Viết Chương 5, 6, 7; sau đó sửa lại phần đóng góp ở 1.6 cho khớp.
2. Tạo `.docx` với Style, Caption, tham chiếu chéo và mục lục tự động.
3. Chèn trích dẫn bằng Zotero hoặc công cụ References của Word.
4. Đọc lại toàn văn một lần chỉ để rút gọn và bỏ thuật ngữ thừa ở Chương 1, 2, 5, 7.

**Xong khi:** file mở được trong Word, mục lục cập nhật đúng, Chương 1–7 dài 30–37 trang.

## 5.4. Phase 4: Kiểm tra và đóng gói

**Nội dung và số liệu**

- [ ] Đủ 7 chương đúng tên và thứ tự, thêm Tài liệu tham khảo.
- [ ] Chương 1–7 từ 25 đến 38 trang.
- [ ] Mọi số trong lời văn khớp bảng, và bảng khớp file nguồn.
- [ ] Mỗi lần nói về độ trễ đều rõ là toàn bộ lệnh OpenSSL CLI.
- [ ] Có câu khai báo: không tuyên bố vượt `tyaf004`, không tái lập LBAA.
- [ ] Có công bố giới hạn file 0 byte, 45/180 vector, lần chạy phụ bị nhiễu.
- [ ] Không còn "phá vỡ dễ dàng", "thuật toán xác định", "p = 0", "tốt nhất tuyệt đối".

**Hình thức**

- [ ] Font, cỡ chữ, giãn dòng, lề đúng trên mọi trang, kể cả bảng.
- [ ] Mục lục, danh mục, tham chiếu chéo đã cập nhật (Ctrl+A, F9); không có "Error! Reference source not found".
- [ ] Hình đọc được khi in đen trắng; chú thích đúng vị trí.
- [ ] Xuất PDF và xem lại từng trang.

**Tài liệu tham khảo**

- [ ] ≥ 10 bài có DOI đã bấm thử; 0 nguồn arXiv hoặc preprint.
- [ ] Mỗi mục trong danh mục được trích ít nhất một lần, và ngược lại.

**Đáp ứng `YeuCau.txt`**

| Yêu cầu | Vị trí | Trạng thái hiện tại |
|---|---|---|
| Câu hỏi, giả thuyết, đối tượng | 1.5, 2.3, 2.4 | Có câu hỏi; giả thuyết cần viết |
| Bài nền và ≥ 5 hạn chế | 1.3, Bảng 1.2 | Đã có 8 ứng viên |
| Dữ liệu NIST: phiên bản, ngày tải, checksum | 3.2 | Có checksum; **thiếu commit và ngày tải** |
| CLI, vector, crypto-agility | 3.4, 3.5 | Có |
| Baseline và biến thể | 4.2–4.5 | Có baseline; biến thể cần xác nhận với thầy |
| ≥ 3 lượt, seed, cấu hình, log | 3.6 | Có |
| Latency, kích thước, ca lỗi, độ ổn định | Chương 4 | Có |
| Tài nguyên, chi phí triển khai | 5.2, 6.1 | **Chưa đo CPU/RAM** |
| Bảng ánh xạ với bài nền | Bảng 5.2 | Có bản ngắn |
| Khóa môi trường | 3.6, 6.4 | Có `environment.json`; chưa có container |
| Đạo đức, dữ liệu công khai | 3.8 | Có |

## 5.5. Dọn secret và dữ liệu cá nhân

- [ ] Gỡ khóa công khai tương ứng khỏi `~/.ssh/authorized_keys` trên máy ảo, rồi tạo khóa mới nếu còn cần. Chỉ xóa file là chưa đủ nếu khóa đã từng được chia sẻ.
- [ ] Loại cả `signature-demo/work/` khỏi gói nộp: `id_ed25519`, `id_ed25519.pub`, `known_hosts`. Nên chuyển khóa ra ngoài repo sau khi chủ sở hữu xác nhận.
- [ ] **Không nén thẳng thư mục dự án**, vì `.gitignore` không có tác dụng với file ZIP. Tạo thư mục nộp mới và chỉ chép file cần thiết.
- [ ] Quét gói nộp: `grep -rIl "PRIVATE KEY" <thư mục nộp>` phải không ra kết quả. Tìm thêm `*.pem`, `*.key`, `.env`, `id_*`.
- [ ] Kiểm tra lịch sử: `git log --all -- signature-demo/work` phải rỗng (khi lập kế hoạch: rỗng).
- [ ] Không nộp `vector-mldsa/internalProjection.json` ở thư mục gốc; `SOURCES.md` ghi file này có khóa kiểm thử. File đang được git theo dõi, nên quyết định riêng nếu công bố repo.
- [ ] Bỏ `__pycache__/`, `.vs/`, `bin/`, `obj/`, `tmp/`, `.codex/` và bản Scyther đóng gói sẵn.
- [ ] `results/` đang bị `.gitignore` bỏ qua. Chép bằng chứng cần nộp sang `evidence/`; che đường dẫn cá nhân như trường `source` trong `stats_summary.json`, nhưng giữ bản gốc.
- [ ] Kiểm tra tên người dùng trong ảnh terminal và thông tin tác giả trong thuộc tính file Word.

**Gói nộp dự kiến:** báo cáo `.docx` và `.pdf`, slide đã chốt, mã nguồn, `evidence/`, README tái lập, `doi-check.csv`.

## 5.6. Rủi ro chính

| Rủi ro | Cách giảm |
|---|---|
| Vượt 38 trang | Kiểm tra số trang sau mỗi chương; cắt theo mục 1.3 |
| Trích sai nội dung bài chưa đọc | Không điền Bảng 1.3 cho bài chưa đọc |
| Thầy hỏi vì sao ML-DSA chậm ở 1 MiB | Trả lời là giả thuyết, hoặc có số đo bổ sung từ Phase 1 |
| Thầy hỏi quan hệ với LBAA | Dùng Bảng 5.2: cùng hướng mật mã lưới, khác bài toán |
| Báo cáo lệch slide | Ghi lại các chỗ báo cáo sửa so với slide (mục 0, điểm 2, 3, 5) và chuẩn bị giải thích |
