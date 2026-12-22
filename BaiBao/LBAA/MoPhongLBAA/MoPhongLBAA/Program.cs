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

// Buoc 1: RA tao va cong bo ma tran A va tham so Q.
Console.WriteLine("RA CONG BO MA TRAN A");
int Q = 7;
int[,] MaTranA;
do { MaTranA = TaoMaTranMau(Q); } while (TinhNghichDao2x2(MaTranA, Q) == null);
Console.WriteLine("Q = " + Q);
Console.WriteLine("Ma tran A:");
Console.WriteLine(MaTranA[0, 0] + " " + MaTranA[0, 1]);
Console.WriteLine(MaTranA[1, 0] + " " + MaTranA[1, 1]);

// Buoc 2: May chu tao ngau nhien X0, s1 va tinh nghich dao cua X0.
Console.WriteLine("MAY CHU DANG KY VOI RA");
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
Console.WriteLine("Ma tran X0 (bi mat, in de kiem tra):");
Console.WriteLine(MaTranX0[0, 0] + " " + MaTranX0[0, 1]);
Console.WriteLine(MaTranX0[1, 0] + " " + MaTranX0[1, 1]);
Console.WriteLine("vector s1 (bi mat, in de kiem tra): [" + VectorS1[0, 0] + ", " + VectorS1[0, 1] + "]");

// Buoc 3: May chu tinh S0, S1 de dang ky voi RA.
(int[,] S0, int[,] S1) = MayChu.TinhS0VaS1(MaTranX0, VectorS1, MaTranA, Q);
Console.WriteLine("S0 = X0 x A mod Q:");
Console.WriteLine(S0[0, 0] + " " + S0[0, 1]);
Console.WriteLine(S0[1, 0] + " " + S0[1, 1]);
Console.WriteLine("S1 = s1 x A mod Q: [" + S1[0, 0] + ", " + S1[0, 1] + "]");

// Buoc 4: RA tao vector rieng cho tung the.
Console.WriteLine("RA DANG KY 3 THE");
int[] VectorX1 = TaoVectorMau(Q);
int[] VectorX2;
do { VectorX2 = TaoVectorMau(Q); } while (VectorX1.SequenceEqual(VectorX2));
int[] VectorX3;
do { VectorX3 = TaoVectorMau(Q); } while (VectorX1.SequenceEqual(VectorX3) || VectorX2.SequenceEqual(VectorX3));
// Buoc 5: RA tinh va luu ID, Psi, phi vao tung the.
Ra.DangKyThe(The1, MaTranA, S0, S1, VectorX1, Q);
Ra.DangKyThe(The2, MaTranA, S0, S1, VectorX2, Q);
Ra.DangKyThe(The3, MaTranA, S0, S1, VectorX3, Q);

// Chi hien thi du lieu luu trong the de kiem tra demo.
Console.WriteLine("The 1 - x1 mau: [" + string.Join(", ", VectorX1) + "]");
The1.HienThiDuLieu();
Console.WriteLine("The 2 - x2 mau: [" + string.Join(", ", VectorX2) + "]");
The2.HienThiDuLieu();
Console.WriteLine("The 3 - x3 mau: [" + string.Join(", ", VectorX3) + "]");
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
    Console.WriteLine("=== 4. THU XAC THUC THE " + (ViTri + 1) + " ===");

    // Buoc 6: May chu tao R1 va dau doc chuyen R1 den the.
    int[] R1 = MayChu.TaoVectorNgauNhien(MaTranA.GetLength(0), Q, ChiPhiMayChu);
    Console.WriteLine("May chu tao R1: [" + string.Join(", ", R1) + "]");
    DauDoc.ChuyenR1DenThe(The, R1);

    // Buoc 7: The tao R2, R3 va tinh thong diep gui may chu.
    int R2 = The.TaoR2NgauNhien(Q, ChiPhiThe);
    int[] R3 = The.TaoR3NgauNhien(MaTranA.GetLength(0), Q, ChiPhiThe);
    var ThongDiep = The.TaoThongDiep(R1, R2, R3, Q, ChiPhiThe);
    Console.WriteLine("R3: [" + string.Join(", ", R3) + "]");
    Console.WriteLine("Gamma: " + ThongDiep.Gamma);

    // Buoc 8: May chu kiem tra Gamma, sau do tinh R4 va Lambda.
    bool TheHopLe = DauDoc.ChuyenThongDiepDenMayChu(MayChu, X0NghichDao,
        VectorS1, R1, ThongDiep.PsiPhay, ThongDiep.Gamma, R3, Q,
        ChiPhiMayChu, out int[] R4, out string Lambda);

    if (!TheHopLe)
    {
        Console.WriteLine("May chu khong xac thuc duoc the. Dung phien.");
        Console.WriteLine("Chi phi the den luc dung:");
        ChiPhiThe.HienThiChiPhi();
        Console.WriteLine("Chi phi may chu den luc dung:");
        ChiPhiMayChu.HienThiChiPhi();
        continue;
    }

    Console.WriteLine("May chu xac thuc the thanh cong.");
    Console.WriteLine("R4: [" + string.Join(", ", R4) + "]");
    Console.WriteLine("Lambda duoc gui cong khai: " + Lambda);

    // Buoc 9: The kiem tra Lambda de xac thuc may chu.
    bool MayChuHopLe = DauDoc.ChuyenThongDiepDenThe(The, R3, R4, Lambda, ChiPhiThe);
    Console.WriteLine(MayChuHopLe
        ? "The xac thuc may chu thanh cong."
        : "The khong xac thuc duoc may chu. Dung phien.");

    // Buoc 10: Hien thi chi phi cua phien xac thuc.
    Console.WriteLine("Chi phi the trong phien:");
    ChiPhiThe.HienThiChiPhi();
    Console.WriteLine("Chi phi may chu trong phien:");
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
