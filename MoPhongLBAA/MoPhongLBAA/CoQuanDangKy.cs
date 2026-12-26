using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace MoPhongLBAA
{
    internal class CoQuanDangKy
    {
        // Tính id thẻ bằng cách nhân ma trận A với vector X
        public int[] TinhIdThe(int[,] MaTranA, int[] VectorX, int Q)
        {
            int[] idThe = PhepToanMaTran.NhanMaTranVector(
                MaTranA, 
                VectorX, 
                Q);
            return idThe;
        }
        // tính psi_T
        public int[] TinhPsiThe(int[,] S0,int[] vectorX, int Q)
        {
            int[] Psithe = PhepToanMaTran.NhanMaTranVector(S0, vectorX, Q);
            return Psithe;
        }
        // tính phi
        public int TinhPhiThe(int[,] S1, int[] vectorX, int Q)
        {
            if(S1.GetLength(0) != 1)
            {
                throw new ArgumentException("S1 phai co dung 1 hàng");
            }
            int[] ketQua = PhepToanMaTran.NhanMaTranVector(S1,vectorX, Q);
            int phiThe= ketQua[0];
            return phiThe;
        }
        // Lưu thông tin đối với RA
        public void DangKyThe(TheRFID the,int[,] MaTranA, int[,] S0, int[,] S1, int[] VectorX, int Q)
        {
            int[] Id = TinhIdThe(MaTranA, VectorX, Q);
            int[] Psi = TinhPsiThe(S0, VectorX, Q);
            int Phi = TinhPhiThe(S1, VectorX, Q);

            the.LuuDuLieu(Id, Psi, Phi);
        }
    }
}
