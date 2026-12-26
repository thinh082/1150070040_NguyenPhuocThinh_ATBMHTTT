using System.Security.Cryptography;
using System.Text;

namespace MoPhongLBAA
{
    internal class HamBam
    {
        // Bam van ban bang SHA-256 de hai ben cung kiem tra du lieu
        private static string BamVanBan(string NoiDung)
        {
            byte[] DuLieu = Encoding.UTF8.GetBytes(NoiDung);
            byte[] KetQua = SHA256.HashData(DuLieu);
            return Convert.ToHexString(KetQua);
        }

        // Tinh gamma tu ID phay, R1 va R3
        public static string TinhGamma(int[] IdPhay, int[] R1, int[] R3)
        {
            string NoiDung = string.Join(",", IdPhay) + "|" + string.Join(",", R1)
                + "|" + string.Join(",", R3);
            return BamVanBan(NoiDung);
        }

        // Tinh lambda tu R3, R4 va phi cua phien
        public static string TinhLambda(int[] R3, int[] R4, int Phi)
        {
            string NoiDung = string.Join(",", R3) + "|" + string.Join(",", R4) + "|" + Phi;
            return BamVanBan(NoiDung);
        }
    }
}
