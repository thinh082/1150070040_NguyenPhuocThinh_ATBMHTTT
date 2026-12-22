"""Giao dien dong lenh: doctor, keygen, sign, verify."""

import argparse
import sys
from pathlib import Path

from common import bam_file, ghi_file, lay_moi_truong, tao_thu_muc_chay
from config import THUAT_TOAN
from crypto import LoiMatMa, kiem_tra_openssl, ky_hoac_xac_minh, tao_khoa


def chinh():
    bo_doc = argparse.ArgumentParser(description="Demo chu ky tach roi RSA-PSS / ECDSA / ML-DSA")
    nhom_lenh = bo_doc.add_subparsers(dest="lenh", metavar="command", required=True)
    nhom_lenh.add_parser("doctor", help="Kiem tra moi truong OpenSSL")
    for lenh in ("keygen", "sign", "verify"):
        lenh_con = nhom_lenh.add_parser(lenh)
        lenh_con.add_argument("--alg", dest="thuat_toan", choices=THUAT_TOAN, required=True)
        lenh_con.add_argument("--keys-dir", dest="thu_muc_khoa", default="keys")
        if lenh != "keygen":
            lenh_con.add_argument("--file", dest="tai_lieu", type=Path, required=True)
            lenh_con.add_argument("--signature", dest="chu_ky", type=Path, help="Mac dinh: FILE.ALG.sig")
            lenh_con.add_argument("--private-key" if lenh == "sign" else "--public-key", dest="khoa", type=Path)
    tham_so = bo_doc.parse_args()

    nhat_ky = {"command": tham_so.lenh}
    ma_thoat = 0
    try:
        nhat_ky["openssl_version"] = kiem_tra_openssl()
        if tham_so.lenh == "doctor":
            nhat_ky["environment"] = lay_moi_truong()
            print(nhat_ky["openssl_version"])
            print("OK: ML-DSA-44/65/87 kha dung.")
        else:
            nhat_ky["algorithm"] = tham_so.thuat_toan
            nhat_ky["configuration"] = THUAT_TOAN[tham_so.thuat_toan]["description"]
            if tham_so.lenh == "keygen":
                khoa_rieng, khoa_cong_khai, nhat_ky["sizes"] = tao_khoa(tham_so.thuat_toan, tham_so.thu_muc_khoa)
                print(f"Khoa rieng: {khoa_rieng}\nKhoa cong khai: {khoa_cong_khai}")
                print(nhat_ky["sizes"])
            else:
                la_ky = tham_so.lenh == "sign"
                loai_khoa = "private" if la_ky else "public"
                khoa = tham_so.khoa or Path(tham_so.thu_muc_khoa) / f"{tham_so.thuat_toan}-{loai_khoa}.pem"
                chu_ky = tham_so.chu_ky or Path(f"{tham_so.tai_lieu}.{tham_so.thuat_toan}.sig")
                hop_le = ky_hoac_xac_minh(tham_so.lenh, tham_so.thuat_toan, tham_so.tai_lieu, khoa, chu_ky)
                if la_ky:
                    print(f"Da ky: {chu_ky} ({chu_ky.stat().st_size} bytes)")
                else:
                    nhat_ky["signature_valid"] = hop_le
                    print("HOP LE" if hop_le else "KHONG HOP LE")
                    ma_thoat = 0 if hop_le else 1
                nhat_ky["document_sha256"] = bam_file(tham_so.tai_lieu)
                nhat_ky["signature_sha256"] = bam_file(chu_ky)
        nhat_ky["status"] = "completed"
    except (LoiMatMa, OSError, ValueError) as loi:
        print(f"LOI: {loi}", file=sys.stderr)
        nhat_ky.update(status="error", error=str(loi))
        ma_thoat = 2
    nhat_ky["exit_code"] = ma_thoat
    file_nhat_ky = tao_thu_muc_chay("results/cli") / "log.json"
    ghi_file(file_nhat_ky, nhat_ky)
    print(f"Log: {file_nhat_ky}")
    return ma_thoat


if __name__ == "__main__":
    sys.exit(chinh())
