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
            Console.WriteLine("R - Tạo ngẫu nhiên: " + SoLanTaoNgauNhien);
            Console.WriteLine("H - Hàm băm: " + SoLanBam);
            Console.WriteLine("M - Nhân ma trận với vector: " + SoLanNhanMaTranVector);
            Console.WriteLine("S - Nhân vector với số: " + SoLanNhanVectorSo);
            Console.WriteLine("Nhân hai số (đếm riêng): " + SoLanNhanHaiSo);
            Console.WriteLine("Tích vô hướng (đếm riêng): " + SoLanTichVoHuong);
        }
    }
}
