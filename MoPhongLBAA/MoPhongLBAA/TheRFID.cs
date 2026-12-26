using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Security.Cryptography;

namespace MoPhongLBAA
{
    internal class TheRFID
    {
        // lưu thông tin của thẻ RFID
        private int[] IdThe = Array.Empty<int>();
        private int[] PsiThe = Array.Empty<int>();
        private int PhiThe;
        public void LuuDuLieu(int[] Id, int[] Psi, int Phi)
        {
            IdThe = (int[])Id.Clone();
            PsiThe = (int[])Psi.Clone();
            PhiThe = Phi;
        }
        public void HienThiDuLieu()
        {
            Console.WriteLine("ID: [" + string.Join(", ", IdThe) + "]");
            Console.WriteLine("Psi: [" + string.Join(", ", PsiThe) + "]");
            Console.WriteLine("Phi: " + PhiThe);
        }
        // Nhận R1 từ máy chủ
        public void NhanR1(int[] R1)
        {
            Console.WriteLine("Nhận R1 từ máy chủ: [" + string.Join(", ", R1) + "]");
        }
        // Tinh thu cac gia tri khi gia su R2 la mot so
        public void TinhGiaTriVoiR2Mau(int R2, int Q)
        {
            int[] IdPhay = new int[IdThe.Length];
            int[] PsiPhay = new int[PsiThe.Length];

            for (int ViTri = 0; ViTri < IdThe.Length; ViTri++)
            {
                IdPhay[ViTri] = PhepToanMaTran.TinhModulo(
                    R2 * IdThe[ViTri],
                    Q
                );
            }

            for (int ViTri = 0; ViTri < PsiThe.Length; ViTri++)
            {
                PsiPhay[ViTri] = PhepToanMaTran.TinhModulo(
                    R2 * PsiThe[ViTri],
                    Q
                );
            }

            int PhiPhay = PhepToanMaTran.TinhModulo(R2 * PhiThe, Q);

            Console.WriteLine("R2 mẫu: " + R2);
            Console.WriteLine("ID phẩy: [" + string.Join(", ", IdPhay) + "]");
            Console.WriteLine("Psi phẩy: [" + string.Join(", ", PsiPhay) + "]");
            Console.WriteLine("Phi phẩy: " + PhiPhay);
        }

        private int PhiPhayTrongPhien;

        // Tao R2 la so khac 0; day la gia dinh cua ban mo phong
        public int TaoR2NgauNhien(int Q, ChiPhiTinhToan ChiPhiThe)
        {
            int R2 = RandomNumberGenerator.GetInt32(1, Q);
            ChiPhiThe.SoLanTaoNgauNhien++;
            return R2;
        }

        // Tao R3; dem ca vector la mot R
        public int[] TaoR3NgauNhien(int SoPhanTu, int Q, ChiPhiTinhToan ChiPhiThe)
        {
            int[] R3 = new int[SoPhanTu];
            for (int ViTri = 0; ViTri < SoPhanTu; ViTri++)
            {
                R3[ViTri] = RandomNumberGenerator.GetInt32(Q);
            }
            ChiPhiThe.SoLanTaoNgauNhien++;
            return R3;
        }

        // Tao thong diep the gui, theo gia dinh R2 la mot so
        public (int[] PsiPhay, string Gamma) TaoThongDiep(int[] R1, int R2, int[] R3, int Q, ChiPhiTinhToan ChiPhiThe)
        {
            int[] IdPhay = new int[IdThe.Length];
            int[] PsiPhay = new int[PsiThe.Length];

            for (int ViTri = 0; ViTri < IdThe.Length; ViTri++)
            {
                IdPhay[ViTri] = PhepToanMaTran.TinhModulo(R2 * IdThe[ViTri], Q);
            }
            ChiPhiThe.SoLanNhanVectorSo++;

            for (int ViTri = 0; ViTri < PsiThe.Length; ViTri++)
            {
                PsiPhay[ViTri] = PhepToanMaTran.TinhModulo(R2 * PsiThe[ViTri], Q);
            }
            ChiPhiThe.SoLanNhanVectorSo++;

            PhiPhayTrongPhien = PhepToanMaTran.TinhModulo(R2 * PhiThe, Q);
            ChiPhiThe.SoLanNhanHaiSo++;
            string Gamma = HamBam.TinhGamma(IdPhay, R1, R3);
            ChiPhiThe.SoLanBam++;
            Console.WriteLine("R2 (giá trị kiểm tra): " + R2);
            Console.WriteLine("ID phẩy: [" + string.Join(", ", IdPhay) + "]");
            Console.WriteLine("Psi phẩy: [" + string.Join(", ", PsiPhay) + "]");
            Console.WriteLine("Phi phẩy: " + PhiPhayTrongPhien);
            return (PsiPhay, Gamma);
        }

        // The kiem tra lambda ma may chu gui ve
        public bool KiemTraMayChu(int[] R3, int[] R4, string Lambda, ChiPhiTinhToan ChiPhiThe)
        {
            string LambdaPhay = HamBam.TinhLambda(R3, R4, PhiPhayTrongPhien);
            ChiPhiThe.SoLanBam++;
            return LambdaPhay == Lambda;
        }
    }
}
