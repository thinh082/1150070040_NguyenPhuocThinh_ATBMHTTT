# Crypto-agility của nguyên mẫu

Mục tiêu: thay thuật toán bằng `--alg` trong cùng giao diện, không đổi luồng
sinh khóa / ký / xác minh và cách lưu kết quả.

## Phạm vi đã xây

- Ba cấu hình được định nghĩa tập trung trong `config.py`.
- Mỗi thuật toán có tên file khóa/chữ ký khác nhau.
- RSA-PSS buộc padding PSS, SHA-256, MGF1 SHA-256, salt 32 byte.
- ECDSA buộc P-256 và SHA-256; public key đầu vào được kiểm tra cấu hình.
- ML-DSA baseline dùng bộ 44, pure và context rỗng; không fallback tự động.
- Nếu công cụ thiếu ML-DSA hoặc khóa không khớp thì báo lỗi, không đổi thuật toán.
- Log ghi cấu hình thuật toán; benchmark ghi phiên bản/build/provider thực tế.

## Giới hạn

- File `.sig` không tự mang metadata thuật toán. Người xác minh phải biết thuật
  toán/cấu hình và nhận đúng public key qua kênh tin cậy. Không đoán từ dữ liệu.
- Tên file, log và metadata bên ngoài chưa được ký như một envelope thống nhất.
- Chưa có thương lượng thuật toán, policy phiên bản, hybrid, PKI hay thu hồi khóa.
- Không khẳng định chống downgrade hoàn chỉnh hoặc chứng minh danh tính người ký.
- Khóa PEM chưa mã hóa, chỉ dùng cho demo. Key management thực tế ngoài phạm vi.

## Threat model cho demo

Cho phép kẻ thử nghiệm sửa tài liệu, chữ ký hoặc thay public key để kiểm tra phản
ứng. Giả định private key không lộ và public key đúng đã được xác thực từ trước.
Không thử tấn công hệ thống ngoài nhóm; chỉ thao tác file test do nhóm kiểm soát.

## Hướng mở rộng

Thêm envelope có version, algorithm ID, parameter set và domain context được
ràng buộc vào dữ liệu ký; thêm policy chấp nhận thuật toán và kiểm thử downgrade.
Đây là kế hoạch cuối kỳ, không phải chức năng đã hoàn thành.
