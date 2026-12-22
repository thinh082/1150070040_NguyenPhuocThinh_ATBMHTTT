"""Doc file nay dau tien: cau hinh thi nghiem duoc dat o mot cho."""

import os
from pathlib import Path

THU_MUC_GOC = Path(__file__).resolve().parent
# Co the thay bang bien moi truong, khong can sua code tren may khac.
OPENSSL = os.environ.get("OPENSSL_BIN", "/opt/openssl-3.5/bin/openssl")
HAT_GIONG = 2026  # Chi dung cho du lieu/thu tu benchmark, KHONG dung sinh khoa.

# Ten khoa trong dict giu tieng Anh vi duoc ghi thang vao environment.json.
THUAT_TOAN = {
    "rsa-pss": {
        "description": "RSA-3072 / PSS / SHA-256 / MGF1-SHA256 / salt 32 bytes",
        "keygen": ["-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072"],
        "signature_options": [
            "-digest", "sha256",
            "-pkeyopt", "rsa_padding_mode:pss",
            "-pkeyopt", "rsa_pss_saltlen:32",
            "-pkeyopt", "rsa_mgf1_md:sha256",
        ],
    },
    "ecdsa": {
        "description": "ECDSA / P-256 (prime256v1) / SHA-256",
        "keygen": ["-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:prime256v1"],
        "signature_options": ["-digest", "sha256"],
    },
    "ml-dsa": {
        "description": "ML-DSA-44 / pure / empty context / randomized signing",
        "keygen": ["-algorithm", "ML-DSA-44"],
        "signature_options": [],
    },
}
