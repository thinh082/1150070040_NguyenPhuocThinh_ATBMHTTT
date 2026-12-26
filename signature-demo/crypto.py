import os
import re
import subprocess
from pathlib import Path

from config import ALGORITHMS, OPENSSL


class CryptoError(RuntimeError):
    """Lỗi công cụ/cấu hình/file; khác với chữ ký không hợp lệ."""


def run_openssl(arguments, check=True):
    try:
        result = subprocess.run(
            [OPENSSL, *map(str, arguments)], capture_output=True,
            timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CryptoError(f"Không chạy được OpenSSL ({OPENSSL}): {error}") from error
    if check and result.returncode != 0:
        detail = (result.stderr + result.stdout).decode("utf-8", errors="replace").strip()
        raise CryptoError(f"OpenSSL lỗi (exit {result.returncode}): {detail}")
    return result


def check_environment():
    version = run_openssl(["version"]).stdout.decode().strip()
    match = re.search(r"OpenSSL (\d+)\.(\d+)\.(\d+)", version)
    if not match or tuple(map(int, match.groups())) < (3, 5, 0):
        raise CryptoError(f"Cần OpenSSL >= 3.5.0, đang dùng: {version}")
    signatures = run_openssl(["list", "-signature-algorithms"]).stdout.decode()
    for name in ("ML-DSA-44", "ML-DSA-65", "ML-DSA-87"):
        if name not in signatures:
            raise CryptoError(f"Provider hiện tại thiếu {name}")
    return version


def require_file(path):
    path = Path(path)
    if not path.is_file():
        raise CryptoError(f"Không tìm thấy file: {path}")
    return path


def key_paths(algorithm, directory="keys"):
    return Path(directory) / f"{algorithm}-private.pem", Path(directory) / f"{algorithm}-public.pem"


def generate_keys(algorithm, directory="keys"):
    private, public = key_paths(algorithm, directory)
    private.parent.mkdir(parents=True, exist_ok=True)
    if private.exists() or public.exists():
        raise CryptoError(f"Khóa đã tồn tại ở {directory}; chọn thư mục khác để tránh ghi đè.")
    # Tạo file trước với quyền chỉ chủ sở hữu đọc/ghi trên Linux.
    descriptor = os.open(private, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(descriptor)
    try:
        run_openssl(["genpkey", *ALGORITHMS[algorithm]["keygen"], "-out", private])
        run_openssl(["pkey", "-in", private, "-pubout", "-out", public])
    except CryptoError:
        # Chỉ xóa các file vừa tạo trong lần sinh khóa thất bại này.
        private.unlink(missing_ok=True)
        public.unlink(missing_ok=True)
        raise
    return private, public


def validate_key(algorithm, key, public=False):
    """Kiểm tra khóa khớp cấu hình, tránh gắn nhãn ECDSA cho khóa RSA."""
    key = require_file(key)
    args = ["pkey", "-in", key, "-text_pub", "-noout"]
    if public:
        args.append("-pubin")
    text = run_openssl(args).stdout.decode("utf-8", errors="replace")
    if algorithm == "rsa-pss":
        matches = "Modulus:" in text and "(3072 bit)" in text
    elif algorithm == "ecdsa":
        matches = "ASN1 OID: prime256v1" in text
    else:
        matches = "ML-DSA-44" in text
    if not matches:
        raise CryptoError(f"Khóa không khớp cấu hình {ALGORITHMS[algorithm]['description']}")


def sign_command(algorithm, document, private, signature):
    return ["pkeyutl", "-sign", "-rawin", "-inkey", str(private),
            "-in", str(document), "-out", str(signature),
            *ALGORITHMS[algorithm]["signature_options"]]


def verify_command(algorithm, document, public, signature):
    return ["pkeyutl", "-verify", "-rawin", "-pubin", "-inkey", str(public),
            "-in", str(document), "-sigfile", str(signature),
            *ALGORITHMS[algorithm]["signature_options"]]


def verification_result(result):
    """Không biến mọi lỗi OpenSSL thành 'chữ ký sai'."""
    message = result.stdout.decode("utf-8", errors="replace").strip()
    if result.returncode == 0 and "Signature Verified Successfully" in message:
        return True
    if result.returncode == 1 and (
        "Signature Verification Failure" in message or "Verification failure" in message
    ):
        return False
    detail = (result.stderr + result.stdout).decode("utf-8", errors="replace").strip()
    raise CryptoError(f"Lỗi xử lý xác minh (exit {result.returncode}): {detail}")


def sign_file(algorithm, document, private, signature):
    document = require_file(document)
    if algorithm == "ml-dsa" and document.stat().st_size == 0:
        raise CryptoError("Backend pkeyutl ML-DSA của demo chưa hỗ trợ file rỗng; đây là giới hạn CLI, không phải ML-DSA.")
    validate_key(algorithm, private)
    signature = Path(signature)
    if signature.exists():
        raise CryptoError(f"File chữ ký đã tồn tại: {signature}. Chọn --signature khác.")
    signature.parent.mkdir(parents=True, exist_ok=True)
    run_openssl(sign_command(algorithm, document, private, signature))


def verify_file(algorithm, document, public, signature):
    require_file(document)
    require_file(signature)
    validate_key(algorithm, public, public=True)
    result = run_openssl(verify_command(algorithm, document, public, signature), check=False)
    return verification_result(result)


def key_sizes(private, public):
    # PEM là file văn bản; DER là mã hóa nhị phân. Không gọi hai số này là
    # kích thước raw của khóa toán học.
    private_der = run_openssl(["pkey", "-in", private, "-outform", "DER"]).stdout
    public_der = run_openssl(["pkey", "-pubin", "-in", public, "-outform", "DER"]).stdout
    return {
        "private_pem_bytes": Path(private).stat().st_size,
        "public_pem_bytes": Path(public).stat().st_size,
        "private_der_bytes": len(private_der),
        "public_spki_der_bytes": len(public_der),
    }
