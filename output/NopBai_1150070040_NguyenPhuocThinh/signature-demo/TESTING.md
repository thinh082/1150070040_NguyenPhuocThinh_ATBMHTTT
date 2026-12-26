# Kiểm tra bản dựng

Đây là ghi nhận kiểm tra phần mềm trên máy phát triển, không phải kết quả
benchmark nộp báo cáo của nhóm.

## Môi trường đã chạy

- Windows x86_64, Python runtime của môi trường phát triển.
- OpenSSL CLI **3.5.7** có sẵn trong Git for Windows.
- Môi trường đích của bạn: Ubuntu 24.04 / OpenSSL **3.5.9**; cần chạy lại ở đó.

## Kết quả đã quan sát

| Kiểm tra | Kết quả |
|---|---|
| Kiểm tra syntax Python | Thành công |
| Checksum hai JSON, ghép ID | Khớp; 180 vector / 12 nhóm |
| Vector trùng nội dung | 0 |
| ML-DSA external/pure sigVer | 45 PASS, 0 FAIL, 0 ERROR; 135 SKIP ngoài phạm vi |
| False accept / false reject trong 45 ca | 0 / 0 |
| Integration test | 24/24 ca khớp hành vi kỳ vọng |
| CLI qua subprocess | 19 lệnh: doctor; sinh khóa/ký/xác minh/tamper/từ chối ghi đè cho 3 thuật toán |
| Benchmark chạy thử | 3 lượt x 2 lần x 2 cỡ file x 3 thuật toán x 2 phép đo = 72 mẫu |
| Xuất benchmark | 72 raw rows, 36 summary rows, 9 key-size rows; completed |

Ca file rỗng ML-DSA được công bố là lỗi backend CLI, không coi là ký thành công.
Số liệu thời gian Windows không được dùng kết luận tốc độ trên Ubuntu.
Các lần chạy kiểm tra ban đầu có lỗi đã được sửa; bảng trên ghi bản chạy thành công
sau sửa, không dùng log thất bại làm kết quả đạt.

## Chạy trên Ubuntu sau clone

```bash
export OPENSSL_BIN=/opt/openssl-3.5/bin/openssl
python3 cli.py doctor
python3 prepare_vectors.py
python3 test_cases.py
python3 test_vectors.py
python3 benchmark.py --rounds 1 --iterations 2 --warmup 1 --sizes 1024
```

Sau khi chạy nhanh thành công, chạy benchmark chính theo README. Không ghi đè
kết quả từ các lượt; chương trình tạo thư mục mới cho từng lần chạy.
