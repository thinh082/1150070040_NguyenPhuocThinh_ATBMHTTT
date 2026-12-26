# Nguồn và phạm vi tái lập

## Tài liệu kỹ thuật

- OpenSSL pkeyutl: https://docs.openssl.org/3.5/man1/openssl-pkeyutl/
- OpenSSL ML-DSA: https://docs.openssl.org/3.5/man7/EVP_SIGNATURE-ML-DSA/
- FIPS 204: https://csrc.nist.gov/pubs/fips/204/final
- ACVP ML-DSA JSON schema (tài liệu dự thảo có thể thay đổi):
  https://pages.nist.gov/ACVP/draft-celi-acvp-ml-dsa.html

## Dữ liệu kiểm thử

Nguồn người dùng đã chỉ định:
https://github.com/usnistgov/ACVP-Server/tree/master/gen-val/json-files/ML-DSA-sigVer-FIPS204

Hai file đi kèm sao chép nguyên byte từ thư mục `vector-mldsa` người dùng cung cấp.
Checksum và kích thước ở `vector-mldsa/manifest.json`. Ngày tạo manifest chỉ là
ngày ghi nhận local, **không thay thế ngày tải gốc**. Chưa biết commit tải gốc nên
manifest ghi null, không suy ra commit từ ảnh chụp màn hình.

Trước nộp cuối kỳ, dùng `prepare_vectors.py --download --commit ... --data-dir ...`
để có bộ tải từ revision cố định, ghi nhận ngày tải thực và checksum. Nếu thay bộ
dữ liệu, chạy lại toàn bộ đánh giá; không trộn đáp án từ revision khác.

Điều khoản upstream cần giữ nguồn và đọc tại:
https://github.com/usnistgov/ACVP-Server#license
Toàn bộ thông báo upstream được giữ trong `vector-mldsa/NIST-NOTICE.txt`.
Không gán license code của dự án cho dữ liệu NIST. Chỉ hai JSON công khai cần
thiết cho kiểm thử được kèm theo; không kèm `internalProjection.json` có test keys.

## Bài báo được giao

Fathenojavan et al., “A post-quantum lattice-based lightweight anonymous
authentication scheme for IoT”, DOI: https://doi.org/10.1093/cybsec/tyaf004

| Mục bài báo | Chương trình này |
|---|---|
| Giao thức xác thực RFID LBAA | Không triển khai |
| Kiểm chứng Scyther / lập luận ROR | Không tái lập |
| Bảng đếm phép toán | Không dùng thay số đo CLI |
| Hướng mật mã hậu lượng tử | Liên quan chủ đề, triển khai ML-DSA theo FIPS 204 |
| Kết quả ký tài liệu và vector NIST | Thực nghiệm riêng của đề tài |

Không tuyên bố code hoặc dữ liệu này là triển khai/dataset của LBAA.
