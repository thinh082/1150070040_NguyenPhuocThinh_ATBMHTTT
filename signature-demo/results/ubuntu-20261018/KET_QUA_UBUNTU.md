# Kết quả chạy trên Ubuntu của nhóm

Ubuntu qua SSH; Python 3.12.3; OpenSSL 3.5.9.

24/24 ca kiểm thử khớp kỳ vọng; 45/45 vector ML-DSA external/pure đạt, 135 SKIP.

Benchmark: 3 lượt x 100 lần x 3 thuật toán x 3 cỡ file x 2 phép đo = 5400 mẫu, không có lỗi.

Thời gian toàn bộ lệnh OpenSSL CLI, có chi phí tiến trình và I/O. Bảng dưới gộp 300 mẫu mỗi ô; CSV summary gốc giữ riêng từng lượt.

| Thuật toán | File (bytes) | Mean ký (ms) | Median ký (ms) | Mean verify (ms) | Median verify (ms) |
|---|---:|---:|---:|---:|---:|
| rsa-pss | 1024 | 9.234 | 9.144 | 5.774 | 5.660 |
| rsa-pss | 65536 | 9.155 | 9.119 | 5.846 | 5.741 |
| rsa-pss | 1048576 | 10.282 | 9.972 | 6.784 | 6.507 |
| ecdsa | 1024 | 6.778 | 6.695 | 5.798 | 5.685 |
| ecdsa | 65536 | 6.866 | 6.764 | 5.864 | 5.745 |
| ecdsa | 1048576 | 7.740 | 7.664 | 6.724 | 6.558 |
| ml-dsa | 1024 | 7.446 | 7.288 | 5.726 | 5.589 |
| ml-dsa | 65536 | 7.753 | 7.636 | 5.987 | 5.876 |
| ml-dsa | 1048576 | 11.347 | 11.207 | 9.627 | 9.403 |

Lưu ý: ML-DSA benchmark dùng bộ 44; file rỗng ML-DSA được báo là giới hạn CLI. Chưa xác minh commit nguồn của vector. Không coi kết quả này là tái lập LBAA.
