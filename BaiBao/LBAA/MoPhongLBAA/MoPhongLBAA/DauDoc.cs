using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace MoPhongLBAA
{
    internal class DauDoc
    {
        // chuyen R1 den the RFID
        public void ChuyenR1DenThe(TheRFID The, int[] R1)
        {
            Console.WriteLine("Dau doc dang chuyen R1 den the.");

            The.NhanR1(R1);
        }

        // Chuyen thong diep cua the den may chu
        public bool ChuyenThongDiepDenMayChu(MayChu MayChuNhan, int[,] X0NghichDao,
            int[,] VectorS1, int[] R1, int[] PsiPhay, string Gamma,
            int[] R3, int Q, ChiPhiTinhToan ChiPhiMayChu,
            out int[] R4, out string Lambda)
        {
            Console.WriteLine("Dau doc chuyen thong diep cua the den may chu.");
            return MayChuNhan.KiemTraThe(X0NghichDao, VectorS1, R1, PsiPhay, Gamma,
                R3, Q, ChiPhiMayChu, out R4, out Lambda);
        }

        // Chuyen R4 va lambda cua may chu den the
        public bool ChuyenThongDiepDenThe(TheRFID The, int[] R3, int[] R4, string Lambda,
            ChiPhiTinhToan ChiPhiThe)
        {
            Console.WriteLine("Dau doc chuyen R4 va lambda den the.");
            return The.KiemTraMayChu(R3, R4, Lambda, ChiPhiThe);
        }
    }
}
