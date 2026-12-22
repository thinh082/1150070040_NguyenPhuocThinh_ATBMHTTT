"""Sinh khoa, ky va xac minh bang cach goi OpenSSL. Khong tu cai dat toan mat ma."""

import os
import re
import subprocess
from pathlib import Path

from config import OPENSSL, THUAT_TOAN


class LoiMatMa(RuntimeError):
    """Loi cong cu/cau hinh/file; khac voi chu ky khong hop le."""


def chay_openssl(tham_so, kiem_tra=True):
    try:
        ket_qua = subprocess.run([OPENSSL, *map(str, tham_so)], capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as loi:
        raise LoiMatMa(f"Khong chay duoc OpenSSL ({OPENSSL}): {loi}") from loi
    if kiem_tra and ket_qua.returncode != 0:
        chi_tiet = (ket_qua.stderr + ket_qua.stdout).decode("utf-8", errors="replace").strip()
        raise LoiMatMa(f"OpenSSL loi (exit {ket_qua.returncode}): {chi_tiet}")
    return ket_qua


def kiem_tra_openssl():
    phien_ban = chay_openssl(["version"]).stdout.decode().strip()
    khop = re.search(r"OpenSSL (\d+)\.(\d+)\.(\d+)", phien_ban)
    if not khop or tuple(map(int, khop.groups())) < (3, 5, 0):
        raise LoiMatMa(f"Can OpenSSL >= 3.5.0, dang dung: {phien_ban}")
    danh_sach = chay_openssl(["list", "-signature-algorithms"]).stdout.decode()
    for ten in ("ML-DSA-44", "ML-DSA-65", "ML-DSA-87"):
        if ten not in danh_sach:
            raise LoiMatMa(f"Provider hien tai thieu {ten}")
    return phien_ban


def tao_khoa(thuat_toan, thu_muc="keys"):
    """Sinh cap khoa; tra ve (khoa rieng, khoa cong khai, kich thuoc)."""
    khoa_rieng = Path(thu_muc) / f"{thuat_toan}-private.pem"
    khoa_cong_khai = Path(thu_muc) / f"{thuat_toan}-public.pem"
    khoa_rieng.parent.mkdir(parents=True, exist_ok=True)
    if khoa_rieng.exists() or khoa_cong_khai.exists():
        raise LoiMatMa(f"Khoa da ton tai o {thu_muc}; chon thu muc khac de tranh ghi de.")
    # Tao file truoc voi quyen chi chu so huu doc/ghi tren Linux.
    os.close(os.open(khoa_rieng, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    try:
        chay_openssl(["genpkey", *THUAT_TOAN[thuat_toan]["keygen"], "-out", khoa_rieng])
        chay_openssl(["pkey", "-in", khoa_rieng, "-pubout", "-out", khoa_cong_khai])
    except LoiMatMa:
        # Chi xoa cac file vua tao trong lan sinh khoa that bai nay.
        khoa_rieng.unlink(missing_ok=True)
        khoa_cong_khai.unlink(missing_ok=True)
        raise
    # PEM la file van ban; DER la ma hoa nhi phan. Khong goi hai so nay la
    # kich thuoc raw cua khoa toan hoc.
    der_rieng = chay_openssl(["pkey", "-in", khoa_rieng, "-outform", "DER"]).stdout
    der_cong_khai = chay_openssl(["pkey", "-pubin", "-in", khoa_cong_khai, "-outform", "DER"]).stdout
    kich_thuoc = {
        "private_pem_bytes": khoa_rieng.stat().st_size,
        "public_pem_bytes": khoa_cong_khai.stat().st_size,
        "private_der_bytes": len(der_rieng),
        "public_spki_der_bytes": len(der_cong_khai),
    }
    return khoa_rieng, khoa_cong_khai, kich_thuoc


def tao_lenh(hanh_dong, thuat_toan, tai_lieu, khoa, chu_ky):
    """Tao tham so OpenSSL; hanh_dong la "sign" hoac "verify"."""
    la_ky = hanh_dong == "sign"
    return ["pkeyutl", f"-{hanh_dong}", "-rawin", *([] if la_ky else ["-pubin"]),
            "-inkey", str(khoa), "-in", str(tai_lieu),
            "-out" if la_ky else "-sigfile", str(chu_ky),
            *THUAT_TOAN[thuat_toan]["signature_options"]]


def doc_ket_qua_xac_minh(ket_qua):
    """Khong bien moi loi OpenSSL thanh 'chu ky sai'."""
    thong_bao = ket_qua.stdout.decode("utf-8", errors="replace").strip()
    if ket_qua.returncode == 0 and "Signature Verified Successfully" in thong_bao:
        return True
    if ket_qua.returncode == 1 and (
        "Signature Verification Failure" in thong_bao or "Verification failure" in thong_bao
    ):
        return False
    chi_tiet = (ket_qua.stderr + ket_qua.stdout).decode("utf-8", errors="replace").strip()
    raise LoiMatMa(f"Loi xu ly xac minh (exit {ket_qua.returncode}): {chi_tiet}")


def ky_hoac_xac_minh(hanh_dong, thuat_toan, tai_lieu, khoa, chu_ky):
    """Ky ("sign") hoac xac minh ("verify") mot file. Tra ve True/False theo ket qua."""
    la_ky = hanh_dong == "sign"
    tai_lieu, khoa, chu_ky = Path(tai_lieu), Path(khoa), Path(chu_ky)
    for duong_dan in (tai_lieu, khoa) if la_ky else (tai_lieu, chu_ky, khoa):
        if not duong_dan.is_file():
            raise LoiMatMa(f"Khong tim thay file: {duong_dan}")
    if la_ky and thuat_toan == "ml-dsa" and tai_lieu.stat().st_size == 0:
        raise LoiMatMa("Backend pkeyutl ML-DSA cua demo chua ho tro file rong; "
                       "day la gioi han CLI, khong phai ML-DSA.")

    # Kiem tra khoa khop cau hinh, tranh gan nhan ECDSA cho khoa RSA.
    van_ban = chay_openssl(["pkey", "-in", khoa, "-text_pub", "-noout",
                            *([] if la_ky else ["-pubin"])]).stdout.decode("utf-8", errors="replace")
    dau_hieu = {"rsa-pss": ("Modulus:", "(3072 bit)"),
                "ecdsa": ("ASN1 OID: prime256v1",),
                "ml-dsa": ("ML-DSA-44",)}[thuat_toan]
    if not all(chuoi in van_ban for chuoi in dau_hieu):
        raise LoiMatMa(f"Khoa khong khop cau hinh {THUAT_TOAN[thuat_toan]['description']}")

    if la_ky:
        if chu_ky.exists():
            raise LoiMatMa(f"File chu ky da ton tai: {chu_ky}. Chon --signature khac.")
        chu_ky.parent.mkdir(parents=True, exist_ok=True)
    ket_qua = chay_openssl(tao_lenh(hanh_dong, thuat_toan, tai_lieu, khoa, chu_ky), kiem_tra=la_ky)
    return True if la_ky else doc_ket_qua_xac_minh(ket_qua)
