# LƯỢC ĐỒ XÁC THỰC ẨN DANH HẠNG NHẸ DỰA TRÊN LƯỚI KHÁNG LƯỢNG TỬ DÀNH CHO IOT
**(A post-quantum lattice-based lightweight anonymous authentication scheme for IoT)**

* **Tác giả:** Sadra Fathenojavan¹, Ali Moeini¹*, Hamid Haj Seyyed Javadi²
* **Đơn vị công tác:**
  1. Khoa Thuật toán và Tính toán, Trường Khoa học Kỹ thuật, Đại học Tehran, Tehran, Iran.
  2. Khoa Kỹ thuật Máy tính, Đại học Shahed, Tehran, Iran.
* **Tác giả liên hệ:** Ali Moeini (Email: Moeini@ut.ac.ir)
* **Tạp chí:** *Journal of Cybersecurity*, 2025, tyaf004 | DOI: https://doi.org/10.1093/cybsec/tyaf004
* **Ngày nhận bài:** 24/12/2022 | **Chỉnh sửa:** 05/09/2024 | **Chấp nhận đăng:** 04/02/2025

---

## TÓM TẮT (ABSTRACT)

Internet vạn vật (IoT) bao gồm một mạng lưới phức tạp gồm các đối tượng thông minh thu thập và trao đổi dữ liệu với nhau thông qua mạng Internet công cộng. Công nghệ nhận dạng qua tần số vô tuyến (RFID) hiện là một trong những công nghệ IoT quan trọng nhất. Để đạt được mục tiêu quản lý thông minh các đối tượng, thẻ RFID lưu trữ các thông điệp được đầu đọc (reader) thu thập trước khi truyền về hệ thống backend để xử lý và phân tích. Điều này tạo nên một mạng lưới tri thức khổng lồ. 

Xét thấy nguy cơ lộ lọt thông tin cá nhân và quyền riêng tư, hành vi theo dõi độc hại và làm giả vẫn là những vấn đề nan giải trong lĩnh vực an ninh mạng, nghiên cứu này đề xuất một kỹ thuật xác thực dựa trên lưới (lattice-based authentication). Giao thức xác thực ẩn danh hạng nhẹ dựa trên lưới được đề xuất mang tên **LBAA** (*Lattice-Based Lightweight Anonymous Authentication*), được xây dựng dựa trên bài toán Nghiệm số nguyên nhỏ không thuần nhất (**ISIS** - *Inhomogeneous Small Integer Solution*), giúp mang lại khả năng kháng các cuộc tấn công lượng tử. 

Ngoài ra, giao thức đạt được các đặc tính: **không thể giả mạo (unforgeability), khả năng mở rộng (scalability), xác thực lẫn nhau (mutual authentication), tính sẵn sàng (availability) và tính bí mật chuyển tiếp hoàn hảo (perfect forward secrecy)**. Giao thức LBAA đảm bảo tính ẩn danh (anonymity) và bất khả truy vết (untraceability) trước cả kẻ tấn công lẫn máy chủ backend dạng "trung thực nhưng tò mò" (honest-but-curious). Giải pháp đề xuất cung cấp cơ chế phòng vệ chống lại các cuộc tấn công trung gian (MITM), tấn công cấu kết giữa các thẻ (tags collaboration), tấn công mất đồng bộ (desynchronization), tấn công truy vết và theo dõi (track and trace), cũng như tấn công phát lại (replay) và mạo danh (impersonation). 

Để chứng minh điều này, chúng tôi phân tích giao thức đề xuất bằng cả phương pháp phân tích phi hình thức lẫn hình thức, bao gồm mô hình Real-or-Random (ROR) và công cụ kiểm chứng Scyther. Cuối cùng, hiệu quả tính toán của kỹ thuật đề xuất được so sánh chi tiết với các nghiên cứu hiện hành.

**Từ khóa:** Mật mã hậu lượng tử (postquantum cryptography); lược đồ xác thực dựa trên lưới (lattice-based authentication scheme); IoT; RFID; tính ẩn danh (anonymity).

---

## 1. GIỚI THIỆU (INTRODUCTION)

Là giai đoạn phát triển tiếp theo của mạng Internet, Internet vạn vật (IoT) kết nối hàng triệu thiết bị công suất thấp và hạn chế về tài nguyên vào mạng lưới [1]. Việc phát triển một tiêu chuẩn mật mã mới có khả năng chống lại máy tính lượng tử là cấp thiết do sức mạnh tính toán ngày càng gia tăng của chúng [2]. Mối đe dọa lượng tử đối với mật mã học hoàn toàn có thể hiện hữu trong các mạng lưới và dịch vụ thiết bị IoT thông minh. Do đó, khi phát triển các giải pháp bảo mật cho thiết bị IoT, cần phải tính đến các yếu tố an ninh hậu lượng tử.

Hệ mật mã dựa trên lưới (lattice-based cryptosystem) là một lựa chọn tuyệt vời cho tương lai nhờ vào tính an toàn vững chắc, phạm vi ứng dụng rộng rãi và hiệu quả cao trong việc ngăn chặn các cuộc tấn công [3]. Hơn nữa, các thuật toán dựa trên lưới ưu tiên sử dụng ma trận và vector trong các trường hữu hạn bậc thấp với các tham số kích thước nhỏ. Đặc tính nổi bật này khiến các thuật toán dựa trên lưới rất phù hợp với môi trường IoT. 

Khó khăn khi đưa ra giải pháp bảo mật dựa trên lưới cho mạng IoT nằm ở chỗ: việc kết nối mọi thứ đòi hỏi các nguyên hàm và giao thức mật mã hạng nhẹ (lightweight) phải phù hợp cho cả các thiết bị IoT thông minh nhiều tài nguyên lẫn các thiết bị bị hạn chế nghiêm ngặt về tài nguyên [4].

Phần lớn các kỹ thuật xác thực ẩn danh hiện nay được xây dựng dựa trên bài toán logarit rời rạc (DLP) và bài toán phân tích thừa số nguyên (IFP). Tuy nhiên, vào năm 1997, Shor đã đề xuất thuật toán lượng tử giải quyết hiệu quả hai bài toán khó này trong thời gian đa thức [5]. Với sự xuất hiện của máy tính lượng tử, các lược đồ xác thực ẩn danh hiện hữu đối mặt với nhiều nguy cơ bảo mật nghiêm trọng [6]. Trong khi đó, các thuật toán lượng tử hiện nay chưa thể giải được các bài toán khó trên lưới trong thời gian đa thức [7].

Phần còn lại của bài báo được cấu trúc như sau:
* Phần **Công trình liên quan (Related work)** điểm lại các nghiên cứu đã công bố về chủ đề này.
* Phần **Kiến thức cơ sở (Preliminaries)** trình bày các định nghĩa và bài toán nền tảng.
* Phần **Giao thức xác thực ẩn danh dựa trên lưới (Lattice-based anonymous authentication protocol)** mô tả chi tiết giao thức LBAA đề xuất.
* Phần **Phân tích an ninh phi hình thức (Informal security analysis)** đánh giá tính an toàn và quyền riêng tư.
* Phần **Phân tích chi phí tính toán (Computation cost analysis)** đánh giá hiệu năng và so sánh với các giải pháp hiện tại.
* Cuối cùng, phần **Kết luận và hướng nghiên cứu tương lai (Conclusion and future directions)** tổng kết bài báo.

---

## 2. CÔNG TRÌNH LIÊN QUAN (RELATED WORK)

Trong những năm qua, nhiều giao thức xác thực đã được đề xuất cho các hệ thống RFID:
* Năm 2021, **Akleylek và Soysaldı [8]** đề xuất lược đồ xác thực an toàn hậu lượng tử sử dụng độ khó của bài toán Nghiệm số nguyên nhỏ không thuần nhất (ISIS) cho thiết bị IoT. Tuy nhiên, lược đồ này có nhược điểm về tính ẩn danh và bất khả truy vết đối với kẻ tấn công cũng như máy chủ backend tò mò.
* **Wu và Zhen-Yu [9]** đề xuất hệ thống xác thực dựa trên ma trận nhằm bảo vệ quyền riêng tư vị trí, tính bảo mật và chống làm giả. Tuy nhiên, lược đồ này không an toàn trước các cuộc tấn công lượng tử.
* **Dassa và Om [10]** đề xuất phương pháp xác thực hiệu quả sử dụng bộ tạo số giả ngẫu nhiên (PRNG) và các phép toán mật mã cơ bản. Do các thẻ RFID thế hệ mới đã tích hợp sẵn PRNG nên phương pháp này rất dễ triển khai, đảm bảo tính bảo mật, toàn vẹn và xác thực khi truyền tin. Tuy nhiên, tính an toàn của phương pháp này cũng bị tổn thương trước tấn công lượng tử.
* Năm 2022, **Gupta et al. [11]** đề xuất giao thức thỏa thuận khóa xác thực hai bên dựa trên lưới (LB-ID-2PAKA) sử dụng mật mã dựa trên danh tính (IBC). Các bài toán khó trên lưới giúp kháng máy tính lượng tử và IBC giúp loại bỏ chi phí quản lý chứng chỉ. Giao thức này được chứng minh an toàn trong mô hình Random Oracle Model và kháng được tấn công MITM, lộ khóa đã biết (known-key), v.v. Dẫu vậy, giao thức vẫn **không thể chống lại các cuộc tấn công theo dõi và truy vết (trace and track attacks)**.

---

## 3. KIẾN THỨC CƠ SỞ (PRELIMINARIES)

### Bảng 1: Bảng ký hiệu (Notations)

| Ký hiệu | Ý nghĩa |
| :--- | :--- |
| $m$ | Ma trận có $m$ hàng |
| $n$ | Ma trận có $n$ cột |
| $q$ | Modulo $q$ |
| $A \in \mathbb{Z}_q^{m \times n}$ | Khóa chia sẻ giữa thẻ và máy chủ |
| $s_1 \in \mathbb{Z}_q^{1 \times m}$ | Vector ngẫu nhiên an toàn do máy chủ tạo ra |
| $X_0 \in \mathbb{Z}_q^{m \times m}$ | Ma trận ngẫu nhiên an toàn do máy chủ tạo ra |
| $x_T \in \mathbb{Z}_q^{n \times 1}$ | Vector ngẫu nhiên an toàn được tạo cho thẻ $T$ |
| $r_1, r_2 \in \mathbb{Z}_q^{1 \times m}$ | Các giá trị/vector ngẫu nhiên do thẻ tạo ra |
| $r_3 \in \mathbb{Z}_q^{1 \times m}$ | Giá trị/vector ngẫu nhiên do máy chủ tạo ra |
| $H$ | Các hàm băm một chiều (One-way hash functions) |

### (1) Lưới (Lattice)

Nhờ tính vững chắc, lưới đã trở thành một công cụ mạnh mẽ cho mật mã học tương lai. Khi có sự hiện diện của máy tính lượng tử, các giả định độ khó trên lưới giúp gia cố độ an toàn cho các hệ mã hóa.

**Định nghĩa 1 (Lưới):**  
Cho một tập hợp các vector $\alpha_1, \alpha_2, \dots, \alpha_n \in \mathbb{R}^m$, một lưới ký hiệu là $\mathcal{L}$ được định nghĩa như sau [12, 13]:
$$\mathcal{L}(\alpha_1, \alpha_2, \dots, \alpha_n) = \left\{ \sum_{i=1}^n x_i \alpha_i : x_i \in \mathbb{Z}^+ \right\} \quad (1)$$

Các vector $\alpha_1, \alpha_2, \dots, \alpha_n$ phải là một tập độc lập tuyến tính và được gọi là các vector cơ sở. Các số nguyên $m$ và $n$ lần lượt là số chiều (dimension) và hạng (rank) của lưới.

Vector khác không ngắn nhất trong $\mathcal{L}$ được gọi là khoảng cách cực tiểu của $\mathcal{L}$, ký hiệu:
$$d_{\min}(\mathcal{L}) = \min_{\alpha \in \mathcal{L} \setminus \{0\}} \|\alpha\| \quad (2)$$

Mỗi lưới $\mathcal{L}$ có thể có nhiều bộ cơ sở khác nhau, nhưng mỗi bộ cơ sở đều có cùng số lượng phần tử.

**Bổ đề 1:**  
Một lưới $\mathcal{L}$ phải có ít nhất một cơ sở để sinh ra $\mathcal{L}$. Cơ sở của $\mathcal{L}$ có thể biểu diễn bằng ma trận $A = [\alpha_1, \alpha_2, \dots, \alpha_n] \in \mathbb{Z}^{n \times m}$. Ma trận $A$ được gọi là ma trận cơ sở mà các cột là tập hợp các vector cơ sở.

**Định nghĩa 2:**  
Cho ma trận cơ sở $A = [\alpha_1, \alpha_2, \dots, \alpha_n] \in \mathbb{Z}^{n \times m}$, lưới $\mathcal{L}$ sinh bởi $A$ trong $\mathbb{R}^m$ được biểu diễn là $\mathcal{L}(A) = [Ax : x \in \mathbb{Z}^n]$, trong đó $Ax$ là phép nhân ma trận - vector thông thường. Trên lưới $\mathcal{L}$, bài toán vector ngắn nhất (**SVP**) và bài toán vector gần nhất (**CVP**) là các giả định khó nền tảng.

**Định nghĩa 3 (SVP - Shortest Vector Problem):**  
Cho lưới $\mathcal{L}(A)$ và ma trận cơ sở $A \in \mathbb{Z}^{n \times m}$, bài toán tìm vector khác không $x \in \mathcal{L}(A)$ sao cho $\|x\| = d_{\min}(\mathcal{L})$ là một bài toán khó.

**Định nghĩa 4 (CVP - Closest Vector Problem):**  
Cho lưới $\mathcal{L}(A)$, ma trận cơ sở $A \in \mathbb{Z}^{n \times m}$, và một vector $y \notin \mathcal{L}$, bài toán tìm vector khác không $x \in \mathcal{L}(A)$ sao cho $\|y - x\| = d_{\min}(\mathcal{L})$ là một bài toán khó.

### (2) Lưới q-ary

Với modulo nguyên $q \approx \text{poly}(m)$, một lưới $\mathcal{L}$ thỏa mãn $\mathbb{Z}_q^m \subseteq \mathcal{L} \subseteq \mathbb{Z}^m$ được gọi là lưới $q$-ary.

**Định nghĩa 5:**  
Cho ma trận modulo $A \in \mathbb{Z}_q^{n \times m}$ với $(n < m)$ và $m \approx \text{poly}(n)$, hai lưới $q$-ary $\Lambda_q^\perp(A)$ và $\Lambda_q(A)$ được định nghĩa:
$$\Lambda_q^\perp(A) = \{x \in \mathbb{Z}^m : Ax = 0 \pmod q\} \quad (3)$$
$$\Lambda_q(A) = \{x \in \mathbb{Z}^m : x = A^T y \pmod q, \forall y \in \mathbb{Z}^n\} \quad (4)$$

Có hai bài toán khó trên lưới $q$-ary được áp dụng trong thiết kế giao thức LBAA:

**Định nghĩa 6 (Bài toán SIS - Small Integer Solution):**  
Cho ma trận modulo $A \in \mathbb{Z}_q^{n \times m}$ và số $\beta \in \mathbb{Z}^+$, việc tìm một vector $x \in \mathbb{Z}^m \setminus \{0\}$ sao cho $Ax = 0 \pmod q$ với $\|x\| \le \beta$ là rất khó.

**Định nghĩa 7 (Bài toán ISIS - Inhomogeneous Small Integer Solution):**  
Cho ma trận modulo $A \in \mathbb{Z}_q^{n \times m}$, số $\beta \in \mathbb{Z}^+$ và một vector ngẫu nhiên $y \in \mathbb{Z}_q^n$, việc tìm một vector $x \in \mathbb{Z}^m \setminus \{0\}$ sao cho $Ax = y \pmod q$ với $\|x\| \le \beta$ là rất khó.

Theo các nghiên cứu [13, 14], các bài toán SIS và ISIS hoàn toàn an toàn trước các cuộc tấn công lượng tử.

---

## 4. GIAO THỨC XÁC THỰC ẨN DANH DỰA TRÊN LƯỚI (LBAA)

Giao thức LBAA được thiết kế cho hệ thống RFID với 3 thực thể tham gia:
1. **Cơ quan đăng ký tin cậy (RA - Registration Authority)**.
2. **Máy chủ backend bán tin cậy (Backend Server S)** (*honest-but-curious*).
3. **Các thẻ (Tags T)**.

LBAA gồm 4 giai đoạn chính:

### (1) Giai đoạn Thiết lập (Setup)
* RA xây dựng ma trận $A \in \mathbb{Z}_q^{m \times n}$ bằng cách cung cấp $y = Ax \pmod q$, và công khai tham số lưới.
* Các hàm băm $H$ được nhúng sẵn vào từng thẻ RFID (để tối ưu chi phí). Máy chủ backend cũng sử dụng chung các hàm băm này.

### (2) Giai đoạn Đăng ký (Registration)
Giai đoạn đăng ký gồm 2 bước:

#### Bước 2.1: Đăng ký máy chủ backend (Backend Server Registration)
* **Đầu vào:** $X_0 \in_R \mathbb{Z}_q^{m \times m}$, $s_1 \in_R \mathbb{Z}_q^{1 \times m}$, $A \in \mathbb{Z}_q^{m \times n}$.
* **Đầu ra:** $S_0, S_1$.
* **Thực hiện:**
  1. Máy chủ $S$ chọn ma trận bí mật $X_0 \in_R \mathbb{Z}_q^{m \times m}$ và vector bí mật $s_1 \in_R \mathbb{Z}_q^{1 \times m}$.
  2. Máy chủ tính $S_0 = X_0 A$ và $S_1 = s_1 A$.
  3. $S$ gửi bộ đôi $\{S_0, S_1\}$ tới RA qua kênh truyền an toàn.
  4. Nhận được thông điệp, RA lưu bộ đôi này vào cơ sở dữ liệu an toàn.

#### Bước 2.2: Đăng ký thẻ (Tag Registration)
* **Đầu vào:** $x_T \in_R \mathbb{Z}_q^{n \times 1}$, $A \in \mathbb{Z}_q^{m \times n}$, $X_0 \in_R \mathbb{Z}_q^{m \times m}$, $s_1 \in_R \mathbb{Z}_q^{1 \times m}$.
* **Đầu ra:** $ID_T, \Psi_T, \phi$.
* **Thực hiện:**
  1. RA chọn vector ngẫu nhiên duy nhất $x_T \in_R \mathbb{Z}_q^{n \times 1}$ cho mỗi thẻ $T$.
  2. RA tính toán:
     $$ID_T = A x_T$$
     $$\Psi_T = S_0 x_T$$
     $$\phi = S_1 x_T$$
  3. RA lưu trữ an toàn bộ ba $(ID_T, \Psi_T, \phi)$ vào bộ nhớ của thẻ $T$.

---

### (3) Giai đoạn Xác thực lẫn nhau (Mutual Authentication)

Mỗi thẻ $T$ trao đổi các thông điệp với máy chủ backend $S$ qua kênh công cộng (thông qua Reader đóng vai trò chuyển tiếp vô tuyến):

* **Bước 1 ($S \to T$):**  
  Máy chủ $S$ chọn vector ngẫu nhiên $r_1 \in_R \mathbb{Z}_q^{1 \times m}$ và gửi $r_1$ tới thẻ $T$.

* **Bước 2 ($T \to S$):**  
  Thẻ $T$ chọn hai vector ngẫu nhiên làm mới $r_2, r_3 \in_R \mathbb{Z}_q^{1 \times m}$, sau đó tính các giá trị làm mù (blinding values):
  $$ID_T' = r_2 ID_T$$
  $$\Psi_T' = r_2 \Psi_T$$
  $$\phi_T' = r_2 \phi$$
  Thẻ $T$ tính giá trị băm kiểm chứng:
  $$\gamma = H(ID_T' \parallel r_1 \parallel r_3)$$
  Sau đó, thẻ $T$ gửi bộ ba $(\Psi_T', \gamma, r_3)$ về phía $S$.

* **Bước 3 ($S \to T$):**  
  Sau khi nhận thông điệp từ $T$, máy chủ $S$ sử dụng ma trận nghịch đảo $X_0^{-1}$ để khôi phục định danh tạm thời:
  $$ID_T'' = X_0^{-1} \Psi_T'$$
  (Do $\Psi_T' = r_2 \Psi_T = r_2 S_0 x_T = r_2 X_0 A x_T = X_0 (r_2 ID_T)$, nên $X_0^{-1} \Psi_T' = r_2 ID_T = ID_T'$).
  
  $S$ tính:
  $$\gamma' = H(ID_T'' \parallel r_1 \parallel r_3)$$
  $S$ kiểm tra xem $\gamma' \stackrel{?}{=} \gamma$:
  * Nếu $\gamma' = \gamma$: $S$ xác nhận thẻ $T$ hợp lệ mà **không cần biết danh tính thực** của $T$.
  * Nếu không bằng nhau: Hủy phiên xác thực (abort).

  Tiếp tục, $S$ sinh vector ngẫu nhiên $r_4 \in_R \mathbb{Z}_q^n$, tính:
  $$\phi'' = s_1 ID_T''$$
  $$\lambda = H(r_3 \parallel r_4 \parallel \phi'')$$
  Sau đó, $S$ gửi bộ đôi $(r_4, \lambda)$ cho thẻ $T$.

* **Bước 4 (Tại thẻ $T$):**  
  Khi nhận được $(r_4, \lambda)$, thẻ $T$ tính:
  $$\lambda' = H(r_3 \parallel r_4 \parallel \phi_T')$$
  Thẻ kiểm tra xem $\lambda' \stackrel{?}{=} \lambda$:
  * Nếu $\lambda' = \lambda$: Thẻ $T$ xác thực máy chủ $S$ thành công (vì chỉ có $S$ sở hữu vector bí mật $s_1$).
  * Nếu không bằng nhau: Hủy phiên xác thực.

### (4) Thỏa thuận khóa (Key Agreement)
Giá trị $\lambda$ và $\lambda'$ bằng nhau và được làm mới trong mỗi phiên xác thực nhờ các số ngẫu nhiên $r_1, r_2, r_3, r_4$. Do đó, thẻ $T$ và máy chủ $S$ có thể dùng $\lambda$ (hoặc $\lambda'$) làm khóa phiên ($SK$) để mã hóa kênh liên lạc an toàn sau đó.

---

## 5. PHÂN TÍCH AN NINH PHI HÌNH THỨC (INFORMAL SECURITY ANALYSIS)

1. **Tính bảo mật (Confidentiality):** Kẻ tấn công nghe lén trên kênh truyền không thể suy ra định danh bí mật $x_T$ của thẻ và các giá trị bí mật $X_0, s_1$ của máy chủ do độ khó của bài toán ISIS.
2. **Xác thực lẫn nhau (Mutual Authentication):** Máy chủ $S$ gửi thử thách $r_1$ và kiểm tra tính hợp lệ của $\gamma = H(ID_T' \parallel r_1 \parallel r_3)$ thông qua ma trận bí mật $X_0$. Ngược lại, thẻ $T$ kiểm tra tính hợp lệ của $\lambda$ thông qua giá trị bí mật $s_1$. Hai bên hoàn tất xác thực lẫn nhau.
3. **Tính sẵn sàng (Availability):** Nhiều giao thức cập nhật giá trị bí mật sau mỗi phiên, khiến chúng dễ bị tấn công làm mất đồng bộ dẫn tới từ chối dịch vụ (DoS). LBAA không yêu cầu cập nhật đồng bộ dữ liệu bí mật trong bộ nhớ sau mỗi phiên, loại bỏ hoàn toàn nguy cơ này.
4. **Tính ẩn danh (Anonymity):** Định danh $ID_T$ luôn được làm mù bởi giá trị ngẫu nhiên $r_2$ sinh mới trong mỗi phiên thành $ID_T' = r_2 ID_T$. Cả kẻ tấn công lẫn máy chủ backend tò mò đều không thể xác định được danh tính thực của thẻ.
5. **Tính bất khả truy vết (Untraceability):** Vì mỗi phiên thẻ đều dùng hệ số ngẫu nhiên mới $r_2 \in_R \mathbb{Z}_q$, mọi thông điệp truyền đi $(\Psi_T', \gamma, r_3)$ đều thay đổi độc lập và ngẫu nhiên, khiến kẻ tấn công không thể theo vết thẻ.
6. **Bí mật chuyển tiếp hoàn hảo (Perfect Forward Secrecy):** Ngay cả khi kẻ tấn công chiếm được thẻ $T$ và đọc toàn bộ dữ liệu bộ nhớ $(ID_T, \Psi_T, \phi)$, hắn cũng không thể giải mã hay truy vết các phiên giao tiếp trong quá khứ do không biết các hệ số làm mù $r_2$ ngẫu nhiên của các phiên trước đó.
7. **Khả năng mở rộng (Scalability):** Hiệu năng và độ an toàn của LBAA không phụ thuộc vào tổng số lượng thẻ trong hệ thống.
8. **Chống tấn công mạo danh (Impersonation Attack):** Kẻ mạo danh thẻ không thể tạo ra $ID_T$ hợp lệ nếu không có $x_T$. Kẻ mạo danh máy chủ không thể phản hồi đúng $\lambda$ nếu không có $X_0$ và $s_1$.
9. **Chống tấn công phát lại (Replay Attack):** Các giá trị băm $\gamma$ và $\lambda$ luôn gắn liền với các số ngẫu nhiên tươi mới $r_1, r_2, r_3, r_4$, khiến việc phát lại các thông điệp cũ bị phát hiện ngay lập tức.
10. **Chống tấn công cấu kết thẻ (Tag Collaboration Attack):** Mỗi thẻ có vector bí mật $x_T$ độc lập do RA phân bổ. Các thẻ độc hại không thể kết hợp dữ liệu với nhau để vượt qua bước 3.
11. **Chống tấn công mất đồng bộ (Desynchronization Attack):** Do các bên không phải cập nhật trạng thái bí mật đồng bộ theo từng phiên, việc kẻ tấn công chặn gói tin không gây mất đồng bộ hệ thống.
12. **Chống tấn công theo dõi và truy vết (Track and Trace Attack):** Các thông điệp được làm mới liên tục qua giá trị ngẫu nhiên $r_2$.
13. **Chống tấn công trung gian (MITM Attack):** Kẻ trung gian không thể giả mạo hay can thiệp thông điệp do tính kháng lượng tử của bài toán ISIS và các khóa bí mật $X_0, s_1$.

---

## 6. PHÂN TÍCH AN NINH HÌNH THỨC (FORMAL SECURITY ANALYSIS)

### 6.1. Kiểm chứng hình thức bằng công cụ Scyther
Giao thức LBAA đã được kiểm chứng an ninh nghiêm ngặt bằng công cụ tự động Scyther cho hai vai trò: **Thẻ (Tag)** và **Máy chủ Backend (Server)**:
* `Claim_Tag1(Tag, Secret, ID)`: Đạt **OK** (Không có tấn công trong phạm vi kiểm tra).
* `Claim_Tag2(Tag, Secret, phi)`: Đạt **OK**.
* `Claim_Tag3(Tag, Secret, psi)`: Đạt **OK**.
* `Claim_Tag4(Tag, Secret, r2)`: Đạt **OK**.
* `Claim_Server4(Tag, Secret, s1)`: Đạt **OK**.
* Kiểm tra khả năng tiếp cận (*characterize*): Cả `LBAA,Tag5` và `LBAA,Server1` đều đạt trạng thái **OK** (Verified).

### 6.2. Mô hình Oracle Real-or-Random (ROR)
Độ an toàn của khóa phiên ($SK$) được đánh giá trước kẻ tấn công chủ động/bị động bằng mô hình ROR với các truy vấn:
* `Send`: Mô phỏng kẻ tấn công chặn, sửa, tạo mới thông điệp truyền đi.
* `Execute`: Mô phỏng kẻ tấn công nghe lén trên kênh công cộng.
* `Test`: Tung đồng xu ngẫu nhiên để phân biệt khóa phiên thực và chuỗi ngẫu nhiên.
* `Reveal`: Tiết lộ khóa phiên đã sinh.

Thông qua chuỗi 4 trò chơi ($GM_0, GM_1, GM_2, GM_3$), bài báo chứng minh được giới hạn lợi thế của kẻ tấn công:
$$Adv_{AKE}^S \le \frac{1}{2} + \frac{q_h^2}{|hash|} + Adv_{ISIS}(t)$$
Trong đó $q_h$ là số lần truy vấn hàm băm, $|hash|$ là không gian đầu ra hàm băm, và $Adv_{ISIS}(t)$ là lợi thế giải bài toán ISIS trong thời gian $t$. Kết quả này khẳng định giao thức đạt độ an toàn ngữ nghĩa (semantic security) theo mô hình RoR.

---

## 7. SO SÁNH VÀ PHÂN TÍCH CHI PHÍ TÍNH TOÁN

### Bảng 3: So sánh yêu cầu an ninh giữa các lược đồ

| Tiêu chí an ninh / Khả năng chống tấn công | Dass et al. [10] | Wu & Zhen-Yu [9] | Akleylek et al. [8] | LBAA (Đề xuất) |
| :--- | :---: | :---: | :---: | :---: |
| **Kháng lượng tử (Quantum resistant)** | ❌ (–) | ❌ (–) | ✅ ($\checkmark$) | ✅ ($\checkmark$) |
| **Tính bảo mật (Confidentiality)** | ✅ | ✅ | ✅ | ✅ |
| **Xác thực hai chiều (Mutual authentication)** | ✅ | ✅ | ✅ | ✅ |
| **Tính sẵn sàng (Availability)** | ❌ | ✅ | ✅ | ✅ |
| **Tính ẩn danh (Anonymity)** | ❌ | ❌ | ❌ | ✅ |
| **Bất khả truy vết (Untraceability)** | ❌ | ❌ | ❌ | ✅ |
| **Bí mật chuyển tiếp hoàn hảo (Perfect forward security)** | ❌ | ❌ | ❌ | ✅ |
| **Khả năng mở rộng (Scalability)** | ❌ | ✅ | ✅ | ✅ |
| **Chống mạo danh (Impersonation attack)** | ❌ | ✅ | ✅ | ✅ |
| **Chống phát lại (Replay attack)** | ✅ | ✅ | ✅ | ✅ |
| **Chống cấu kết thẻ (Tags collaboration attack)** | ❌ | ❌ | ❌ | ✅ |
| **Chống mất đồng bộ (Desynchronization attack)** | ✅ | ❌ | ❌ | ✅ |
| **Chống theo dõi & truy vết (Track and trace attack)** | ❌ | ❌ | ❌ | ✅ |
| **Chống tấn công trung gian (MITM attack)** | ✅ | ✅ | ✅ | ✅ |

### Bảng 4: So sánh chi phí tính toán (Computation Costs)

| Giao thức | Thẻ (Tag) | Đầu đọc (Reader) | Máy chủ Backend |
| :--- | :--- | :---: | :--- |
| **Dass et al. [10]** | $1C + 1XOR + 2H + 4R$ | $3R$ | $2R + 1H + 1XOR$ |
| **Wu và Zhen-Yu [9]** | $1R + 2H + 3M + 1XOR$ | $1R$ | $1H + 2M + 1XOR$ |
| **Akleylek et al. [8]** | $1R + 2H + 3M + 2S$ | $1R$ | $1H + 2M + 2S$ |
| **LBAA (Đề xuất)** | **$2R + 2H + 1M + 2S$** | **Không có (–)** | **$2R + 2H + M + S$** |

*Chú thích các phép toán:*
* $R$: Chi phí sinh số giả ngẫu nhiên.
* $H$: Chi phí hàm băm.
* $M$: Chi phí nhân ma trận - vector.
* $S$: Chi phí nhân vector - vô hướng.
* $XOR$: Chi phí phép toán XOR.
* $C$: Chi phí phép ghép chuỗi (concatenation).

**Nhận xét:**
* Đầu đọc (Reader) trong giao thức LBAA hoàn toàn không tốn chi phí tính toán (chỉ đóng vai trò chuyển tiếp vô tuyến).
* Trên Thẻ RFID và Máy chủ Backend, chi phí tính toán của LBAA là **thấp nhất** trong số các giao thức có khả năng kháng máy tính lượng tử (chỉ gồm $1M + 2S$ trên thẻ thay vì $3M + 2S$ như Akleylek et al.).

---

## 8. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (CONCLUSION AND FUTURE WORKS)

Bài báo đề xuất **LBAA**, một giao thức xác thực dựa trên lưới hạng nhẹ và mới lạ dành cho các hệ thống RFID. Giao thức đảm bảo trọn vẹn tính ẩn danh và bất khả truy vết của các thẻ ngay cả trước máy chủ backend dạng "trung thực nhưng tò mò". 

Thông qua các phân tích an ninh hình thức và phi hình thức, nghiên cứu chứng minh LBAA thỏa mãn đầy đủ các thuộc tính bảo mật trọng yếu của IoT mà các lược đồ trước đây chưa đáp ứng được. Chi phí tính toán trên thẻ, đầu đọc và máy chủ đều được tối ưu hóa ở mức thấp nhất. Dựa trên bài toán khó ISIS, giao thức hoàn toàn vững chắc trước các mối đe dọa từ máy tính lượng tử trong tương lai.

---

## TÀI LIỆU THAM KHẢO CHÍNH (REFERENCES)
1. Rajmohan T, Nguyen PH, Ferry N. A decade of research on patterns and architectures for IoT security. *Cybersecurity* 2022;5:1–29.
2. Septien-Hernandez J-A, et al. A comparative study of post-quantum cryptosystems for Internet-of-Things applications. *Sensors* 2022;22:489.
3. Xu R, Cheng C, Qin Y. et al. Lighting the way to a smart world: lattice-based cryptography for Internet of Things. 2018. *arXiv:1805.04880*.
4. Kumar A, Ottaviani C, Singh Gill S. et al. Securing the future Internet of Things with post-quantum cryptography. *Secur Priv* 2022;5:e200.
5. Greenwell RN. Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer. *Coll Math J* 2000;31:70.
6. Cui Y, Yu S, Li F. A lattice-based anonymous authentication for privacy protection of medical data. *Springer*, 2021, 228–38.
7. Liao Z, Huang Q, Chen X. A fully dynamic forward-secure group signature from lattice. *Cybersecurity* 2022;5:1–14.
8. Akleylek S, Soysaldı M. A new lattice-based authentication scheme for IoT. *J Inf Secur Appl* 2022;64:103053.
9. Wu Z-Y. An radio-frequency identification security authentication mechanism for Internet of Things applications. *Int J Distrib Sens Netw* 2019;15:155014771986222.
10. Dass P, Om H. A secure authentication scheme for RFID systems. *Proc Comput Sci* 2016;78:100–6.
11. Gupta DS, Ray S, Singh T. et al. Post-quantum lightweight identity-based two-party authenticated key exchange protocol for Internet of Vehicles with probable security. *Comput Commun* 2022;181:69–79.
12. Peikert C. A decade of lattice cryptography. *FNT Theoret Comput Sci* 2016;10:283–424.
13. Ajtai M. Generating hard instances of lattice problems. *ACM STOC*, 1996, 99–108.
14. Gupta DS, Biswas GP. Design of lattice-based ElGamal encryption and signature schemes using SIS problem. *Trans Emerg Tel Tech* 2018;29:e3255.
15. Le TMC, Xuan TP, Le VT. Advancing security protocol verification: a comparative study of Scyther, Tamarin. *JTE* 2024;19:43–53.
16. Kondi Y, Shelat A. Improved straight-line extraction in the random oracle model with applications to signature aggregation. *Springer Nature*, 2022, 279–309.
