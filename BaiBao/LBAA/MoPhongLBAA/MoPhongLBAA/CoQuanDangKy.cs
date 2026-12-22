using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace MoPhongLBAA
{
    internal class CoQuanDangKy
    {
        // Tinh ID, Psi, Phi cua the roi luu vao the
        public void DangKyThe(TheRFID The, int[,] MaTranA, int[,] S0, int[,] S1, int[] VectorX, int Q)
        {
            if (S1.GetLength(0) != 1)
            {
                throw new ArgumentException("S1 phai co dung 1 hang");
            }
            int[] Id = PhepToanMaTran.NhanMaTranVector(MaTranA, VectorX, Q);
            int[] Psi = PhepToanMaTran.NhanMaTranVector(S0, VectorX, Q);
            int Phi = PhepToanMaTran.NhanMaTranVector(S1, VectorX, Q)[0];
            The.LuuDuLieu(Id, Psi, Phi);
        }
    }
}
