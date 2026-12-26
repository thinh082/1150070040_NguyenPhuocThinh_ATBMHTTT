# Flow LBAA để trình bày bằng miệng

Các phép toán ma trận và vector bên dưới thực hiện theo modulo q. Đây là cách diễn giải theo mô tả chính của bài báo, với r2 được hiểu là một số vô hướng để các phép nhân nhất quán; bài báo có chỗ mô tả r2 là vector.

## 1. Thiết lập

Cơ quan đăng ký RA tạo ma trận A và thiết lập các tham số hệ thống cùng hàm băm H.

## 2. Đăng ký máy chủ

Máy chủ tạo ma trận bí mật X0 và vector bí mật s1. Máy chủ tính:

- S0 = X0 × A mod q
- S1 = s1 × A mod q

Máy chủ gửi S0 và S1 cho RA qua kênh an toàn. RA lưu hai giá trị này. Máy chủ giữ bí mật X0 và s1. Để thực hiện bước xác thực như bài báo, X0 cần khả nghịch theo modulo q.

## 3. Đăng ký thẻ

Với mỗi thẻ T, RA tạo một vector ngẫu nhiên riêng xT và tính:

- IDT = A × xT mod q
- PsiT = S0 × xT mod q
- PhiT = S1 × xT mod q

RA nạp ba giá trị IDT, PsiT và PhiT vào bộ nhớ của thẻ T qua kênh an toàn. Quy trình được lặp cho từng thẻ; bài báo không nêu rõ RA phải lưu lại bộ ba này cho từng thẻ.

## 4. Xác thực hai chiều

1. Máy chủ tạo giá trị ngẫu nhiên r1 và gửi r1 cho thẻ.
2. Thẻ tạo r2 và r3 ngẫu nhiên, rồi tính:
   - IDT' = r2 × IDT mod q
   - PsiT' = r2 × PsiT mod q
   - PhiT' = r2 × PhiT mod q
   - gamma = H(IDT' || r1 || r3)
3. Thẻ gửi (PsiT', gamma, r3) cho máy chủ.
4. Máy chủ tính IDT'' = X0^(-1) × PsiT' mod q và gamma' = H(IDT'' || r1 || r3). Máy chủ so sánh gamma' với gamma. Nếu khác thì dừng; nếu bằng thì chấp nhận thẻ theo cơ chế của bài báo.
5. Máy chủ tạo r4 ngẫu nhiên, tính PhiT'' = s1 × IDT'' mod q và lambda = H(r3 || r4 || PhiT''). Sau đó máy chủ gửi (r4, lambda) cho thẻ.
6. Thẻ tính lambda' = H(r3 || r4 || PhiT') và so sánh lambda' với lambda. Nếu bằng thì chấp nhận máy chủ; nếu khác thì dừng.

## 5. Khóa phiên và điểm cần lưu ý

Phần mô tả chính của bài báo nói dùng lambda làm khóa phiên, nhưng lambda được gửi công khai; thuật toán 3 lại ghi đầu ra khóa phiên là Phi''. Đây là sự không nhất quán và vấn đề bảo mật cần phân tích trước khi triển khai thực tế. Bài báo cũng chưa đặc tả đầy đủ các tham số và cách mã hóa dữ liệu cho hàm băm.

Nguồn: Fathenojavan và cộng sự, *A post-quantum lattice-based lightweight anonymous authentication scheme for IoT*, 2025, DOI: 10.1093/cybsec/tyaf004.
