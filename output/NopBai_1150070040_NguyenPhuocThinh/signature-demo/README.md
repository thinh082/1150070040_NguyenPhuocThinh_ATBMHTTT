# So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu

Nguyên mẫu giữa kỳ: Python gọi OpenSSL, ký tách rời trên byte của file.
Không nhúng chữ ký PDF, không quản lý PKI/chứng thư số và không tái lập giao thức LBAA.

Sau clone, kiểm tra nhanh bằng `python3 cli.py doctor`, `python3 prepare_vectors.py`,
`python3 test_cases.py` và `python3 test_vectors.py`. Đọc `TESTING.md` để biết phần
đã được kiểm tra trên máy phát triển và phần còn phải chạy lại trên Ubuntu.

## 1. Đọc code theo thứ tự này

| File | Bạn cần hiểu gì? |
|---|---|
| `config.py` | Cấu hình ba thuật toán, đường dẫn OpenSSL, seed |
| `crypto.py` | Sinh khóa, tạo lệnh ký/xác minh, xử lý kết quả OpenSSL |
| `cli.py` | Nhận tham số dòng lệnh, gọi các hàm, xuất log |
| `test_cases.py` | Chạy các trường hợp đúng/sai cho cả ba thuật toán |
| `test_vectors.py` | Đọc JSON NIST, chuyển public key, đối chiếu đáp án |
| `benchmark.py` | Warmup, đo nhiều lượt, lưu CSV và thống kê |
| `common.py` | Ghi CSV/JSON, checksum và cấu hình môi trường |
| `prepare_vectors.py` | Kiểm tra checksum hoặc tải vector từ commit cố định |

Không có code toán mật mã tự chế. Chú thích tiếng Việt giải thích các điểm quan trọng.

## 2. Môi trường Ubuntu

- Python >= 3.10; môi trường mục tiêu Ubuntu 24.04 / Python 3.12.
- OpenSSL mục tiêu **3.5.9** tại `/opt/openssl-3.5/bin/openssl`.
- Không có dependency Python ngoài standard library; không cần `pip install`.
- Cần lưu version/build thực tế cùng kết quả; xem `environment.json`.

Clone repo sau khi bạn tự publish thư mục dự án lên GitHub:

```bash
git clone URL_REPO_CUA_BAN
cd TEN_THU_MUC_REPO
python3 --version
export OPENSSL_BIN=/opt/openssl-3.5/bin/openssl
python3 cli.py doctor
```

Mỗi terminal mới cần đặt lại `OPENSSL_BIN` nếu OpenSSL ở chỗ khác mặc định.
Không thay OpenSSL hệ thống. Mã chấp nhận >= 3.5 để tiện kiểm tra, nhưng thí nghiệm
chính phải dùng cùng **3.5.9** trên mọi lượt và mọi máy so sánh.

## 3. Cấu hình được so sánh

| Nhãn CLI | Cấu hình |
|---|---|
| `rsa-pss` | RSA 3072 bit; PSS; SHA-256; MGF1 SHA-256; salt 32 byte |
| `ecdsa` | P-256 / prime256v1; SHA-256; chữ ký ASN.1 DER |
| `ml-dsa` | ML-DSA-44; pure; context rỗng; ký có ngẫu nhiên |

Đây là cấu hình baseline, không khẳng định mức an toàn hậu lượng tử tương đương.
Benchmark dùng ML-DSA-44; vector sigVer kiểm tra thêm ML-DSA-65 và ML-DSA-87.
ML-DSA xử lý băm nội bộ theo chuẩn; không tự băm SHA-256 trước rồi gọi đó là pure ML-DSA.

## 4. Demo từng bước

Chạy trong thư mục repo. Sinh khóa một lần:

```bash
python3 cli.py keygen --alg rsa-pss
python3 cli.py keygen --alg ecdsa
python3 cli.py keygen --alg ml-dsa
```

Khóa riêng PEM chưa mã hóa, chỉ phục vụ demo cục bộ; trên Linux đặt quyền 600.
Không đưa khóa riêng lên GitHub. Lệnh từ chối ghi đè khóa/chữ ký có sẵn.

Ký và xác minh cùng một tài liệu bằng cả ba cấu hình:

```bash
python3 cli.py sign --alg rsa-pss --file examples/document.txt
python3 cli.py verify --alg rsa-pss --file examples/document.txt

python3 cli.py sign --alg ecdsa --file examples/document.txt
python3 cli.py verify --alg ecdsa --file examples/document.txt

python3 cli.py sign --alg ml-dsa --file examples/document.txt
python3 cli.py verify --alg ml-dsa --file examples/document.txt
```

File chữ ký mặc định là `TEN_FILE.THUAT_TOAN.sig`. Có thể dùng `--signature PATH`.
Ví dụ có thể thay tài liệu mẫu bằng PDF; chương trình vẫn ký trên byte, không nhúng chữ ký.

Sửa tài liệu nhưng dùng chữ ký cũ:

```bash
mkdir -p work
cp examples/document.txt work/changed.txt
printf '\nNoi dung bi sua\n' >> work/changed.txt
python3 cli.py verify --alg ml-dsa --file work/changed.txt \
  --signature examples/document.txt.ml-dsa.sig
```

Kết quả mong đợi `KHÔNG HỢP LỆ`. Mã thoát CLI: 0 hợp lệ/thành công,
1 chữ ký không hợp lệ, 2 lỗi file/công cụ/cấu hình. Khi gõ `echo $?`, lệnh này
phải đặt ngay sau lệnh cần kiểm tra. Đừng dùng khóa cùng nội dung dưới tên khác
để giả làm ca sai khóa: phải sinh một cặp khác cùng thuật toán.

```bash
python3 cli.py keygen --alg ml-dsa --keys-dir work/other-keys
python3 cli.py verify --alg ml-dsa --file examples/document.txt \
  --public-key work/other-keys/ml-dsa-public.pem
```

Chạy lại demo với `--keys-dir`/`--signature` mới hoặc tái sử dụng các khóa cũ;
không chạy keygen lại trên cùng thư mục.

## 5. Tự động kiểm tra trường hợp đúng/sai

```bash
python3 test_cases.py
```

8 ca mỗi thuật toán, tổng 24: tài liệu gốc, sửa tài liệu, sai khóa, sửa chữ ký,
cắt ngắn chữ ký, khóa hỏng, thiếu file và file rỗng. Chữ ký bị cắt có thể bị từ
chối bằng kết quả invalid hoặc lỗi decode; CSV phân biệt hai trường hợp.
Với file rỗng, RSA/ECDSA ký-xác minh được; ML-DSA backend `pkeyutl` được đánh dấu
chưa hỗ trợ và báo lỗi rõ ràng. Đây là giới hạn CLI của demo, không phải giới hạn
thuật toán ML-DSA. Ca này đạt nghĩa là xử lý đúng giới hạn đã công bố.
Khóa thử nghiệm nằm trong thư mục tạm, tự xóa khi xong. Không dùng khóa demo sẵn.

## 6. Kiểm thử NIST ML-DSA

```bash
python3 prepare_vectors.py
python3 test_vectors.py
```

Hai JSON đi kèm được sao chép từ file người dùng cung cấp, có checksum trong
`vector-mldsa/manifest.json`. Chưa xác minh commit và ngày tải gốc: không tự
nhận một commit/ngày tải giả. Xem `SOURCES.md`.

Script chọn các nhóm `external/pure`: hiện tại tgId **1, 3, 5**, tổng **45 vector**:
9 expected-valid, 36 expected-invalid. 135 ca internal/preHash được ghi `SKIP`.
Mỗi vector dùng public key/message/signature/context từ prompt; đáp án chỉ dùng
đối chiếu sau khi OpenSSL chạy. Context hex nhị phân được chuyển đúng bằng
`hexcontext-string`. Khóa raw được đóng gói thành SubjectPublicKeyInfo DER.

- `PASS`: kết quả khớp kỳ vọng, gồm cả chữ ký sai bị từ chối đúng.
- `FAIL`: kết quả mật mã trái kỳ vọng.
- `ERROR`: không xử lý được vector/cấu hình, KHÔNG tính thành từ chối đúng.
- `SKIP`: ngoài phạm vi đã chọn, KHÔNG tính đạt.

Đây là kiểm thử offline bằng vector tham chiếu, không phải chứng nhận NIST/CAVP.
Không dùng `validation.json` có sẵn làm kết quả chạy của nhóm.

Nếu muốn tải lại từ upstream, chọn commit đầy đủ của NIST và dùng thư mục mới:

```bash
python3 prepare_vectors.py --download --commit FULL_40_HEX_COMMIT \
  --data-dir vector-mldsa-pinned
python3 test_vectors.py --data-dir vector-mldsa-pinned
```

## 7. Benchmark

Chạy nhanh để kiểm tra script, **không dùng làm kết quả báo cáo**:

```bash
python3 benchmark.py --rounds 1 --iterations 2 --warmup 1 --sizes 1024
```

Thí nghiệm giữa kỳ: 3 lượt, mỗi lượt 100 lần ký và xác minh cho từng cấu hình/file:

```bash
python3 benchmark.py --rounds 3 --iterations 100 --warmup 3
```

Mặc định dùng dữ liệu byte sinh xác định (1 KiB, 64 KiB, 1 MiB), seed 2026.
Đây là corpus tổng hợp cho benchmark, không phải dataset LBAA hoặc vector NIST.
Không cần train/test: không có học máy. Seed chỉ điều khiển dữ liệu/thứ tự chạy;
khóa, RSA salt, ECDSA nonce và ML-DSA randomness vẫn do OpenSSL sinh an toàn.

Hoặc dùng tài liệu thực (chỉ tài liệu công khai/được phép):

```bash
python3 benchmark.py --rounds 3 --iterations 100 \
  --files examples/document.txt duong-dan/tai-lieu.pdf
```

File trùng nội dung được loại bằng SHA-256. Trong một lượt, dùng cùng bộ tài liệu
cho cả ba thuật toán; thứ tự job được trộn có seed. Mỗi thuật toán có một khóa mới
mỗi lượt, tái sử dụng trong lượt. Đây là kết quả thăm dò với cỡ mẫu khóa nhỏ.

**Phạm vi đo:** toàn bộ lệnh OpenSSL, gồm spawn tiến trình, tải khóa, đọc file,
thực hiện phép toán, xuất kết quả/ghi chữ ký. Không gọi đây là latency lõi thuật toán.
Sinh khóa, chuẩn bị dữ liệu, warmup, ghi CSV nằm ngoài thời gian đo.
Không chạy VM khác/tác vụ nặng khi đo; ghi nhận cấu hình VM và máy chủ trong báo cáo.

Mỗi lần chạy tạo thư mục mới trong `results/benchmark/`:

| File | Nội dung |
|---|---|
| `raw.csv` | Tất cả phép đo, thứ tự, exit code, số byte chữ ký |
| `summary.csv` | Mean, median, sample SD, p95 nearest-rank, min/max theo lượt |
| `key-sizes.csv` | Khóa PEM và DER; public key DER là SPKI |
| `environment.json` | Phiên bản/build/provider, hệ điều hành, CPU/RAM, seed, hash dữ liệu, git |
| `REPORT.md` | Bảng ngắn để đọc/lấy số đưa vào slide |

Mỗi lần ký ECDSA có thể cho độ dài DER khác nhau; xem min/max thay vì chỉ một số.
Kích thước khóa là kích thước **file mã hóa PEM/DER**, không phải raw key.
Đo một phép ký rồi xác minh ngay chữ ký đó, giữ mọi mẫu, không bỏ outlier tùy tiện.
Nếu một phép đo lỗi thì dừng, đánh dấu failed, giữ raw đã có. Không dùng lượt lỗi
làm kết quả hoàn chỉnh. Chưa có CI/kiểm định thống kê cho kết luận vượt trội.

## 8. Giới hạn và hướng cuối kỳ

- Chỉ ký/xác minh file tách rời; không có chứng thư, danh tính hay trust store.
- Cấu hình hiện tại cố định; hỗ trợ chuyển thuật toán qua CLI là crypto-agility ở
  mức nguyên mẫu, chưa phải một hệ thống chống downgrade hoàn chỉnh.
- Một hướng phân tích thêm: ảnh hưởng kích thước file, đã có ba mức kích thước.
- Chưa có RSA/ECDSA reference vectors, ML-DSA keyGen/sigGen và chế độ preHash/internal.
- Không mô phỏng máy tính lượng tử; benchmark không chứng minh an toàn mật mã.
- Bài LBAA là xác thực RFID: chương trình này không tái lập Scyther/ROR hay chứng minh LBAA.
- Môi trường đóng gói này chưa phải lock toàn bộ OS/compiler. Trước cuối kỳ cần
  thêm image/container khóa digest hoặc ghi manifest package/build đầy đủ.

## 9. Đưa lên GitHub

**Chỉ publish nội dung thư mục `signature-demo`**, không publish cả thư mục cha
có poster/tài liệu cá nhân. `.gitignore` bỏ keys, work, kết quả và chữ ký sinh ra.
Muốn nộp kết quả, sao chép các CSV/JSON/REPORT đã kiểm tra vào thư mục `evidence/`
và xem lại metadata không lộ tên máy, đường dẫn cá nhân hay secret trước khi commit.

Trong thư mục dự án:

```bash
git init
git add .
git status
git commit -m "Add readable digital signature demo"
git branch -M main
git remote add origin URL_REPO_CUA_BAN
git push -u origin main
```

Bạn tự tạo repo trống trên GitHub và thay URL. Không có lệnh publish tự động.
Repo cần có `vector-mldsa/prompt.json`, `expectedResults.json`, `manifest.json`.
Chạy `python3 prepare_vectors.py` trên Ubuntu sau clone để kiểm tra byte không đổi.

Đọc `SOURCES.md` trước khi công bố. Chương trình chưa được cấp giấy phép mã nguồn
mặc định; nhóm tự quyết định license cho phần code của mình khi publish.
