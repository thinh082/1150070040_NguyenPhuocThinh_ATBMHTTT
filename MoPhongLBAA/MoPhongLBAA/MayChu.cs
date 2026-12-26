using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Security.Cryptography;

namespace MoPhongLBAA
{
    internal class MayChu
    {
        // tính S0
        public int[,] TinhS0(int[,] MaTranX0, int[,] MaTranA, int Q)
        {
            int[,] S0 = PhepToanMaTran.NhanHaiMaTran(MaTranX0, MaTranA, Q);
            return S0;
        }
        // tính S1
        public int[,] TinhS1(int[,] Vector, int[,] MaTranA, int Q)
        {
            int[,] S1 = PhepToanMaTran.NhanHaiMaTran(Vector, MaTranA, Q);
            return S1;
        }
        // Tao mot vector ngau nhien; dem ca vector la mot R
        public int[] TaoVectorNgauNhien(int SoPhanTu, int Q, ChiPhiTinhToan ChiPhiMayChu)
        {
            int[] Vector = new int[SoPhanTu];
            for (int ViTri = 0; ViTri < SoPhanTu; ViTri++)
            {
                Vector[ViTri] = RandomNumberGenerator.GetInt32(Q);
            }
            ChiPhiMayChu.SoLanTaoNgauNhien++;
            return Vector;
        }

        // Kiem tra the va tinh lambda neu thong diep hop le
        public bool KiemTraThe(int[,] X0NghichDao, int[,] VectorS1, int[] R1,
            int[] PsiPhay, string Gamma, int[] R3, int Q,
            ChiPhiTinhToan ChiPhiMayChu, out int[] R4, out string Lambda)
        {
            Lambda = "";
            R4 = Array.Empty<int>();
            int[] IdHaiPhay = PhepToanMaTran.NhanMaTranVector(X0NghichDao, PsiPhay, Q);
            ChiPhiMayChu.SoLanNhanMaTranVector++;
            string GammaPhay = HamBam.TinhGamma(IdHaiPhay, R1, R3);
            ChiPhiMayChu.SoLanBam++;

            if (GammaPhay != Gamma)
            {
                return false;
            }

            R4 = TaoVectorNgauNhien(2, Q, ChiPhiMayChu);
            int[] KetQuaPhi = PhepToanMaTran.NhanMaTranVector(VectorS1, IdHaiPhay, Q);
            // s1 la vector hang; dem phep nay rieng la tich vo huong.
            ChiPhiMayChu.SoLanTichVoHuong++;
            Lambda = HamBam.TinhLambda(R3, R4, KetQuaPhi[0]);
            ChiPhiMayChu.SoLanBam++;
            return true;
        }
    }
}
