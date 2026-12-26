using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace MoPhongLBAA
{
    internal class DauDoc
    {
        // chuyển R1 đến thẻ RFID
        public void ChuyenR1DenThe(TheRFID The, int[] R1)
        {
            Console.WriteLine("Đầu đọc đang chuyển R1 đến thẻ.");

            The.NhanR1(R1);
        }

        // Chuyen thong diep cua the den may chu
        public bool ChuyenThongDiepDenMayChu(MayChu Server, int[,] X0NghichDao,
            int[,] VectorS1, int[] R1, int[] PsiPhay, string Gamma,
            int[] R3, int Q, ChiPhiTinhToan ChiPhiMayChu,
            out int[] R4, out string Lambda)
        {
            Console.WriteLine("Đầu đọc chuyển thông điệp của thẻ đến máy chủ.");
            return Server.KiemTraThe(X0NghichDao, VectorS1, R1, PsiPhay, Gamma,
                R3, Q, ChiPhiMayChu, out R4, out Lambda);
        }

        // Chuyen R4 va lambda cua may chu den the
        public bool ChuyenThongDiepDenThe(TheRFID The, int[] R3, int[] R4, string Lambda,
            ChiPhiTinhToan ChiPhiThe)
        {
            Console.WriteLine("Đầu đọc chuyển R4 và lambda đến thẻ.");
            return The.KiemTraMayChu(R3, R4, Lambda, ChiPhiThe);
        }
    }
}
