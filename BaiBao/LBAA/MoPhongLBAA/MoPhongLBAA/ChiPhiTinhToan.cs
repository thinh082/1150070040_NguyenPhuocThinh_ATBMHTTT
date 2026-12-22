namespace MoPhongLBAA
{
    internal class ChiPhiTinhToan
    {
        public int SoLanTaoNgauNhien = 0;
        public int SoLanBam = 0;
        public int SoLanNhanMaTranVector = 0;
        public int SoLanNhanVectorSo = 0;
        public int SoLanNhanHaiSo = 0;
        public int SoLanTichVoHuong = 0;

        // Hien thi chi phi da dem trong mot phien xac thuc
        public void HienThiChiPhi()
        {
            Console.WriteLine("R - Tao ngau nhien: " + SoLanTaoNgauNhien);
            Console.WriteLine("H - Ham bam: " + SoLanBam);
            Console.WriteLine("M - Nhan ma tran voi vector: " + SoLanNhanMaTranVector);
            Console.WriteLine("S - Nhan vector voi so: " + SoLanNhanVectorSo);
            Console.WriteLine("Nhan hai so (dem rieng): " + SoLanNhanHaiSo);
            Console.WriteLine("Tich vo huong (dem rieng): " + SoLanTichVoHuong);
        }
    }
}
