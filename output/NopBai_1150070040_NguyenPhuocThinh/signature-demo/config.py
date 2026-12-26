"""Đọc file này đầu tiên: cấu hình thí nghiệm được đặt ở một chỗ."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Có thể thay bằng biến môi trường, không cần sửa code trên máy khác.
OPENSSL = os.environ.get("OPENSSL_BIN", "/opt/openssl-3.5/bin/openssl")
SEED = 2026  # Chỉ dùng cho dữ liệu/thứ tự benchmark, KHÔNG dùng sinh khóa.

ALGORITHMS = {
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
