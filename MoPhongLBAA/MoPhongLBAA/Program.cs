using MoPhongLBAA;
using System.Security.Cryptography;
Console.OutputEncoding = System.Text.Encoding.UTF8;

// Tao cac doi tuong mo phong; chua su dung phan cung RFID.
CoQuanDangKy Ra = new CoQuanDangKy();
MayChu MayChu = new MayChu();
DauDoc DauDoc = new DauDoc();
TheRFID The1 = new TheRFID();
TheRFID The2 = new TheRFID();
TheRFID The3 = new TheRFID();

// Step 1: RA tao va cong bo ma tran A va tham so Q.
Console.WriteLine("RA CÔNG BỐ MA TRẬN A");
int Q = 7;
int[,] MaTranA;
do { MaTranA = TaoMaTranMau(Q); } while (TinhNghichDao2x2(MaTranA, Q) == null);
Console.WriteLine("Q = " + Q);
Console.WriteLine("Ma trận A:");
Console.WriteLine(MaTranA[0, 0] + " " + MaTranA[0, 1]);
Console.WriteLine(MaTranA[1, 0] + " " + MaTranA[1, 1]);

// Step 2: May chu tao ngau nhien X0, s1 va tinh nghich dao cua X0.
Console.WriteLine("MÁY CHỦ ĐĂNG KÝ VỚI RA");
int[,] MaTranX0;
int[,]? X0NghichDao;
do
{
    MaTranX0 = TaoMaTranMau(Q);
    X0NghichDao = TinhNghichDao2x2(MaTranX0, Q);
} while (X0NghichDao == null);
int[,] VectorS1;
do { VectorS1 = new int[,] { { RandomNumberGenerator.GetInt32(Q), RandomNumberGenerator.GetInt32(Q) } }; }
while (VectorS1[0, 0] == 0 && VectorS1[0, 1] == 0);
Console.WriteLine("Ma trận X0 (bí mật, in để kiểm tra):");
Console.WriteLine(MaTranX0[0, 0] + " " + MaTranX0[0, 1]);
Console.WriteLine(MaTranX0[1, 0] + " " + MaTranX0[1, 1]);
Console.WriteLine("vector s1 (bí mật, in để kiểm tra): [" + VectorS1[0, 0] + ", " + VectorS1[0, 1] + "]");

// Step 3: May chu tinh S0, S1 de dang ky voi RA.
int[,] S0 = MayChu.TinhS0(MaTranX0, MaTranA, Q);
int[,] S1 = MayChu.TinhS1(VectorS1, MaTranA, Q);
Console.WriteLine("S0 = X0 x A mod Q:");
Console.WriteLine(S0[0, 0] + " " + S0[0, 1]);
Console.WriteLine(S0[1, 0] + " " + S0[1, 1]);
Console.WriteLine("S1 = s1 x A mod Q: [" + S1[0, 0] + ", " + S1[0, 1] + "]");

// Step 4: RA tao vector rieng cho tung the.
Console.WriteLine("RA ĐĂNG KÝ 3 THẺ");
int[] VectorX1 = TaoVectorMau(Q);
int[] VectorX2;
do { VectorX2 = TaoVectorMau(Q); } while (VectorX1.SequenceEqual(VectorX2));
int[] VectorX3;
do { VectorX3 = TaoVectorMau(Q); } while (VectorX1.SequenceEqual(VectorX3) || VectorX2.SequenceEqual(VectorX3));
// Step 5: RA tinh va luu ID, Psi, phi vao tung the.
Ra.DangKyThe(The1, MaTranA, S0, S1, VectorX1, Q);
Ra.DangKyThe(The2, MaTranA, S0, S1, VectorX2, Q);
Ra.DangKyThe(The3, MaTranA, S0, S1, VectorX3, Q);

// Chi hien thi du lieu luu trong the de kiem tra demo.
Console.WriteLine("Thẻ 1 - x1 mẫu: [" + string.Join(", ", VectorX1) + "]");
The1.HienThiDuLieu();
Console.WriteLine("Thẻ 2 - x2 mẫu: [" + string.Join(", ", VectorX2) + "]");
The2.HienThiDuLieu();
Console.WriteLine("Thẻ 3 - x3 mẫu: [" + string.Join(", ", VectorX3) + "]");
The3.HienThiDuLieu();

// Bat dau xac thuc lan luot tung the qua dau doc.
TheRFID[] DanhSachThe = { The1, The2, The3 };

for (int ViTri = 0; ViTri < DanhSachThe.Length; ViTri++)
{
    TheRFID The = DanhSachThe[ViTri];
    // Moi phien co bo dem rieng cho the va may chu.
    ChiPhiTinhToan ChiPhiThe = new ChiPhiTinhToan();
    ChiPhiTinhToan ChiPhiMayChu = new ChiPhiTinhToan();
    Console.WriteLine();
    Console.WriteLine("=== 4. THỬ XÁC THỰC THẺ " + (ViTri + 1) + " ===");

    // Step 6: May chu tao R1 va dau doc chuyen R1 den the.
    int[] R1 = MayChu.TaoVectorNgauNhien(MaTranA.GetLength(0), Q, ChiPhiMayChu);
    Console.WriteLine("Máy chủ tạo R1: [" + string.Join(", ", R1) + "]");
    DauDoc.ChuyenR1DenThe(The, R1);

    // Step 7: The tao R2, R3 va tinh thong diep gui may chu.
    int R2 = The.TaoR2NgauNhien(Q, ChiPhiThe);
    int[] R3 = The.TaoR3NgauNhien(MaTranA.GetLength(0), Q, ChiPhiThe);
    var ThongDiep = The.TaoThongDiep(R1, R2, R3, Q, ChiPhiThe);
    Console.WriteLine("R3: [" + string.Join(", ", R3) + "]");
    Console.WriteLine("Gamma: " + ThongDiep.Gamma);

    // Step 8: May chu kiem tra Gamma, sau do tinh R4 va Lambda.
    bool TheHopLe = DauDoc.ChuyenThongDiepDenMayChu(MayChu, X0NghichDao,
        VectorS1, R1, ThongDiep.PsiPhay, ThongDiep.Gamma, R3, Q,
        ChiPhiMayChu, out int[] R4, out string Lambda);

    if (!TheHopLe)
    {
        Console.WriteLine("Máy chủ không xác thực được thẻ. Dừng phiên.");
        Console.WriteLine("Chi phí thẻ đến lúc dừng:");
        ChiPhiThe.HienThiChiPhi();
        Console.WriteLine("Chi phí máy chủ đến lúc dừng:");
        ChiPhiMayChu.HienThiChiPhi();
        continue;
    }

    Console.WriteLine("Máy chủ xác thực thẻ thành công.");
    Console.WriteLine("R4: [" + string.Join(", ", R4) + "]");
    Console.WriteLine("Lambda được gửi công khai: " + Lambda);

    // Step 9: The kiem tra Lambda de xac thuc may chu.
    bool MayChuHopLe = DauDoc.ChuyenThongDiepDenThe(The, R3, R4, Lambda, ChiPhiThe);
    Console.WriteLine(MayChuHopLe
        ? "Thẻ xác thực máy chủ thành công."
        : "Thẻ không xác thực được máy chủ. Dừng phiên.");

    // Step 10: Hien thi chi phi cua phien xac thuc.
    Console.WriteLine("Chi phí thẻ trong phiên:");
    ChiPhiThe.HienThiChiPhi();
    Console.WriteLine("Chi phí máy chủ trong phiên:");
    ChiPhiMayChu.HienThiChiPhi();
}

// Tao ma tran 2 x 2 gom cac so tu 0 den Q - 1.
static int[,] TaoMaTranMau(int Q)
{
    return new int[,] { { RandomNumberGenerator.GetInt32(Q), RandomNumberGenerator.GetInt32(Q) },
                        { RandomNumberGenerator.GetInt32(Q), RandomNumberGenerator.GetInt32(Q) } };
}

// Tao vector mau khac vector 0.
static int[] TaoVectorMau(int Q)
{
    int[] Vector;
    do { Vector = new int[] { RandomNumberGenerator.GetInt32(Q), RandomNumberGenerator.GetInt32(Q) }; }
    while (Vector[0] == 0 && Vector[1] == 0);
    return Vector;
}

// Tim nghich dao ma tran 2 x 2 theo modulo Q nho.
static int[,]? TinhNghichDao2x2(int[,] MaTran, int Q)
{
    int DinhThuc = PhepToanMaTran.TinhModulo(MaTran[0, 0] * MaTran[1, 1] - MaTran[0, 1] * MaTran[1, 0], Q);
    int NghichDaoDinhThuc = 0;
    for (int So = 1; So < Q; So++)
        if (PhepToanMaTran.TinhModulo(DinhThuc * So, Q) == 1) { NghichDaoDinhThuc = So; break; }
    if (NghichDaoDinhThuc == 0) return null;
    return new int[,] {
        { PhepToanMaTran.TinhModulo(NghichDaoDinhThuc * MaTran[1, 1], Q), PhepToanMaTran.TinhModulo(-NghichDaoDinhThuc * MaTran[0, 1], Q) },
        { PhepToanMaTran.TinhModulo(-NghichDaoDinhThuc * MaTran[1, 0], Q), PhepToanMaTran.TinhModulo(NghichDaoDinhThuc * MaTran[0, 0], Q) } };
}
