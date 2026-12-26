# Các thành phần tham gia LBAA

Bài báo nêu ba thành phần chính: cơ quan đăng ký tin cậy (RA), máy chủ hậu phương bán tin cậy và các thẻ RFID. Đầu đọc RFID có trong bối cảnh hệ thống, nhưng vai trò trong giao thức chưa được mô tả rõ.

- **RA:** thiết lập tham số, đăng ký máy chủ và cấp thông tin ban đầu cho thẻ qua kênh an toàn. Có thể hình dung là hệ thống quản lý của tổ chức phát hành thẻ; bài báo chưa chỉ rõ đơn vị vận hành hay cách triển khai.
- **Thẻ RFID:** lưu thông tin được cấp, tạo giá trị ngẫu nhiên, tính toán và trao đổi thông điệp khi xác thực. Có thể gắn trên hàng hóa, thẻ ra vào hoặc đối tượng cần quản lý. Khả năng một loại thẻ cụ thể chạy được giao thức cần đánh giá thêm.
- **Máy chủ hậu phương:** đăng ký với RA, xác thực hai chiều với thẻ và tạo khóa phiên. Máy chủ được giả định trung thực nhưng tò mò: thực hiện đúng giao thức nhưng có thể tìm cách suy ra danh tính thẻ. Có thể thuộc hệ thống quản lý kho hoặc kiểm soát ra vào.
- **Đầu đọc RFID:** thường giao tiếp vô tuyến với thẻ và kết nối về máy chủ trong hệ thống thực tế. Có thể hình dung đầu đọc chuyển tiếp thông điệp, nhưng bài báo không mô tả đầu đọc thành một bên riêng trong các bước trao đổi, chưa làm rõ cơ chế chuyển tiếp hoặc mức độ tin cậy.

Khi chuẩn bị, RA đăng ký máy chủ và cấp thông tin cho thẻ. Khi sử dụng, có thể hình dung đường đi vật lý là thẻ ⇄ đầu đọc ⇄ máy chủ; đây là cách hình dung triển khai, không phải quy định đầy đủ của bài báo. Trong mô tả logic, bài báo viết thẻ và máy chủ trao đổi trực tiếp.

Nguồn: Fathenojavan và cộng sự, *A post-quantum lattice-based lightweight anonymous authentication scheme for IoT*, 2025, DOI: 10.1093/cybsec/tyaf004.
