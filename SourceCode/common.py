"""Tien ich luu bang chung. Khong ghi khoa bi mat hoac noi dung file vao log."""

import csv
import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from config import OPENSSL


def bam_file(duong_dan):
    bo_bam = hashlib.sha256()
    with Path(duong_dan).open("rb") as luong:
        for khoi in iter(lambda: luong.read(1024 * 1024), b""):
            bo_bam.update(khoi)
    return bo_bam.hexdigest()


def ghi_file(duong_dan, du_lieu):
    """Ghi CSV neu duoi file la .csv (du lieu la danh sach dict), con lai ghi JSON."""
    duong_dan = Path(duong_dan)
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    if duong_dan.suffix != ".csv":
        duong_dan.write_text(json.dumps(du_lieu, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return
    with duong_dan.open("w", newline="", encoding="utf-8") as luong:
        if du_lieu:
            bo_ghi = csv.DictWriter(luong, fieldnames=list(du_lieu[0]))
            bo_ghi.writeheader()
            bo_ghi.writerows(du_lieu)


def tao_thu_muc_chay(thu_muc_cha):
    # Moi lan chay mot thu muc moi, khong ghi de ket qua cu.
    duong_dan = Path(thu_muc_cha) / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    duong_dan.mkdir(parents=True, exist_ok=False)
    return duong_dan


def lay_moi_truong():
    def chay_lenh(lenh):
        try:
            ket_qua = subprocess.run(lenh, capture_output=True, text=True, timeout=30)
            return (ket_qua.stdout + ket_qua.stderr).strip()
        except (OSError, subprocess.TimeoutExpired) as loi:
            return str(loi)

    la_linux = sys.platform.startswith("linux")
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "os": platform.platform(),
        "machine": platform.machine(),
        "python": sys.version,
        "openssl_path": str(OPENSSL),
        "openssl_version": chay_lenh([OPENSSL, "version", "-a"]),
        "providers": chay_lenh([OPENSSL, "list", "-providers"]),
        "cpu": chay_lenh(["lscpu"]) if la_linux else platform.processor(),
        "memory": chay_lenh(["free", "-b"]) if la_linux else "not collected",
        "git_commit": chay_lenh(["git", "rev-parse", "HEAD"]),
        "git_status": chay_lenh(["git", "status", "--porcelain"]),
        "openssl_environment": {ten: os.environ.get(ten) for ten in
                                ("OPENSSL_CONF", "OPENSSL_MODULES", "OPENSSL_ENGINES")},
    }
