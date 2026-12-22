"""Kiem thu tich hop that: tao khoa va goi OpenSSL, khong gia lap mat ma.

Chay: python3 test_cases.py
Ket qua: CSV tung ca va JSON cau hinh. Khoa tam tu xoa khi xong.
"""

import sys
import tempfile
from pathlib import Path

from common import ghi_file, lay_moi_truong, tao_thu_muc_chay
from config import THUAT_TOAN
from crypto import LoiMatMa, kiem_tra_openssl, ky_hoac_xac_minh, tao_khoa


def chinh():
    kiem_tra_openssl()
    thu_muc_ra = tao_thu_muc_chay("results/test-cases")
    ghi_file(thu_muc_ra / "environment.json", lay_moi_truong())
    cac_dong = []
    with tempfile.TemporaryDirectory(prefix="signature-tests-") as tam:
        goc = Path(tam)
        tai_lieu = goc / "document with spaces.txt"
        tai_lieu.write_text("Tai lieu demo giua ky.\n", encoding="utf-8")
        da_sua = goc / "changed.txt"
        da_sua.write_bytes(tai_lieu.read_bytes() + b"CHANGED")
        file_rong = goc / "empty.bin"
        file_rong.write_bytes(b"")
        khoa_hong = goc / "broken-public.pem"
        khoa_hong.write_text("not a public key", encoding="ascii")
        for thuat_toan in THUAT_TOAN:
            khoa_rieng, khoa_cong_khai, _ = tao_khoa(thuat_toan, goc / thuat_toan / "original")
            _, khoa_khac, _ = tao_khoa(thuat_toan, goc / thuat_toan / "other")
            chu_ky = goc / f"{thuat_toan}.sig"
            ky_hoac_xac_minh("sign", thuat_toan, tai_lieu, khoa_rieng, chu_ky)
            chu_ky_sua = goc / f"{thuat_toan}-damaged.sig"
            du_lieu = bytearray(chu_ky.read_bytes())
            du_lieu[-1] ^= 1  # Doi mot bit, giu do dai va dinh dang ECDSA.
            chu_ky_sua.write_bytes(du_lieu)
            chu_ky_cut = goc / f"{thuat_toan}-truncated.sig"
            chu_ky_cut.write_bytes(chu_ky.read_bytes()[:8])
            chu_ky_rong = goc / f"{thuat_toan}-empty.sig"
            cac_ca = [
                ("original", tai_lieu, khoa_cong_khai, chu_ky, "valid"),
                ("modified_document", da_sua, khoa_cong_khai, chu_ky, "invalid"),
                ("wrong_public_key", tai_lieu, khoa_khac, chu_ky, "invalid"),
                ("modified_signature", tai_lieu, khoa_cong_khai, chu_ky_sua, "invalid"),
                # ASN.1 decode loi co the duoc OpenSSL bao la loi xu ly.
                ("truncated_signature", tai_lieu, khoa_cong_khai, chu_ky_cut, "rejected"),
                ("malformed_key", tai_lieu, khoa_hong, chu_ky, "error"),
                ("missing_document", goc / "missing.txt", khoa_cong_khai, chu_ky, "error"),
                # Gioi han backend CLI voi ML-DSA duoc cong bo, khong gia la ky thanh cong.
                ("empty_document", file_rong, khoa_cong_khai, chu_ky_rong,
                 "error" if thuat_toan == "ml-dsa" else "valid"),
            ]
            for ten, van_ban, khoa, chu_ky_ca, mong_doi in cac_ca:
                chi_tiet = ""
                try:
                    if ten == "empty_document":
                        ky_hoac_xac_minh("sign", thuat_toan, van_ban, khoa_rieng, chu_ky_ca)
                    hop_le = ky_hoac_xac_minh("verify", thuat_toan, van_ban, khoa, chu_ky_ca)
                    thuc_te = "valid" if hop_le else "invalid"
                except LoiMatMa as loi:
                    thuc_te, chi_tiet = "error", str(loi)
                khop = thuc_te == mong_doi or (mong_doi == "rejected" and thuc_te in ("invalid", "error"))
                cac_dong.append({"algorithm": thuat_toan, "case": ten, "expected": mong_doi,
                                 "actual": thuc_te, "matched": khop, "detail": chi_tiet})
                print(f"{'PASS' if khop else 'FAIL'} {thuat_toan:8} {ten}: {thuc_te}")
    ghi_file(thu_muc_ra / "cases.csv", cac_dong)
    tom_tat = {"total": len(cac_dong), "passed": sum(dong["matched"] for dong in cac_dong)}
    ghi_file(thu_muc_ra / "summary.json", tom_tat)
    print(f"Ket qua: {tom_tat}; luu tai {thu_muc_ra}")
    return 0 if tom_tat["passed"] == tom_tat["total"] else 1


if __name__ == "__main__":
    try:
        sys.exit(chinh())
    except (LoiMatMa, OSError) as loi:
        print(f"LOI: {loi}", file=sys.stderr)
        sys.exit(2)
