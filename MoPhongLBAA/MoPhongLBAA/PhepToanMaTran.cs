using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace MoPhongLBAA
{
    internal class PhepToanMaTran
    {
        // Tính modulo
        public static int TinhModulo(int So, int Q)
        {
            int ketQUa = ((So % Q) + Q) % Q;
            return ketQUa;
        }
        // Nhân ma trận với vector
        public static int[] NhanMaTranVector(int[,] MaTran,int[] vector , int Q)
        {
            int soHang = MaTran.GetLength(0);
            int soCot = MaTran.GetLength(1);
            if(soCot != vector.Length)
            {
                throw new ArgumentException("Số cột của ma trận phải bằng số phần tử của vector.");
            }
            int[] ketQua = new int[soHang];
            for(int hang = 0;hang < soHang; hang++)
            {
                int tong = 0;
                for(int cot = 0; cot < soCot; cot++)
                {
                    tong = tong + MaTran[hang, cot] * vector[cot];
                }
                ketQua[hang] = TinhModulo(tong, Q);
            }
            return ketQua;
        }
        // Nhân ma trận với ma trận
        public static int[,] NhanHaiMaTran(int[,] MaTran1, int[,] MaTran2, int Q)
        {
            int soHang1 = MaTran1.GetLength(0);
            int soCot1 = MaTran1.GetLength(1);

            int soHang2 = MaTran2.GetLength(0);
            int soCot2 = MaTran2.GetLength(1);

            if(soCot1 != soHang2)
            {
                throw new ArgumentException("Số cột của ma trận 1 phải bằng số hàng của ma trận 2.");
            }
            int[,] ketQua = new int[soHang1, soCot2];
            for(int Hang = 0; Hang < soHang1; Hang++)
            {
                for(int Cot = 0; Cot < soCot2; Cot++)
                {
                    int tong = 0;
                    for(int k =0; k <soCot1; k++)
                    {
                        tong += MaTran1[Hang, k] * MaTran2[k, Cot];
                    }
                    ketQua[Hang, Cot] = TinhModulo(tong, Q); 
                }
            }
            return ketQua;
        }
    }
}
