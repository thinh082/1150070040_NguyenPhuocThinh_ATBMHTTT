"""Integration tests thật: tạo khóa và gọi OpenSSL, không giả lập mật mã.

Chạy: python3 test_cases.py
Kết quả: CSV từng ca và JSON cấu hình. Khóa tạm tự xóa khi xong.
"""

import sys
import tempfile
from pathlib import Path

from common import environment, new_run_dir, write_csv, write_json
from config import ALGORITHMS
from crypto import (CryptoError, check_environment, generate_keys,
                    sign_file, verify_file)


def main():
    check_environment()
    output = new_run_dir("results/test-cases")
    write_json(output / "environment.json", environment())
    rows = []
    with tempfile.TemporaryDirectory(prefix="signature-tests-") as temporary:
        root = Path(temporary)
        document = root / "document with spaces.txt"
        document.write_text("Tài liệu demo giữa kỳ.\n", encoding="utf-8")
        changed = root / "changed.txt"
        changed.write_bytes(document.read_bytes() + b"CHANGED")
        empty = root / "empty.bin"
        empty.write_bytes(b"")
        for algorithm in ALGORITHMS:
            private, public = generate_keys(algorithm, root / algorithm / "original")
            _, other_public = generate_keys(algorithm, root / algorithm / "other")
            signature = root / f"{algorithm}.sig"
            sign_file(algorithm, document, private, signature)
            damaged = root / f"{algorithm}-damaged.sig"
            data = bytearray(signature.read_bytes())
            data[-1] ^= 1  # Đổi một bit, giữ độ dài và định dạng ECDSA.
            damaged.write_bytes(data)
            truncated = root / f"{algorithm}-truncated.sig"
            truncated.write_bytes(signature.read_bytes()[:8])
            broken_key = root / "broken-public.pem"
            broken_key.write_text("not a public key", encoding="ascii")
            cases = [
                ("original", document, public, signature, "valid"),
                ("modified_document", changed, public, signature, "invalid"),
                ("wrong_public_key", document, other_public, signature, "invalid"),
                ("modified_signature", document, public, damaged, "invalid"),
                # ASN.1 decode lỗi có thể được OpenSSL báo là lỗi xử lý.
                ("truncated_signature", document, public, truncated, "rejected"),
                ("malformed_key", document, broken_key, signature, "error"),
                ("missing_document", root / "missing.txt", public, signature, "error"),
            ]
            empty_signature = root / f"{algorithm}-empty.sig"
            if algorithm == "ml-dsa":
                # Giới hạn backend CLI được công bố, không giả là ký thành công.
                try:
                    sign_file(algorithm, empty, private, empty_signature)
                    actual, detail = "valid", ""
                except CryptoError as error:
                    actual, detail = "error", str(error)
                rows.append({"algorithm": algorithm, "case": "empty_document",
                             "expected": "error", "actual": actual,
                             "matched": actual == "error", "detail": detail})
                print(f"{'PASS' if actual == 'error' else 'FAIL'} {algorithm:8} empty_document: {actual} (CLI limitation)")
            else:
                sign_file(algorithm, empty, private, empty_signature)
                cases.append(("empty_document", empty, public, empty_signature, "valid"))
            for name, message, key, sig, expected in cases:
                detail = ""
                try:
                    actual = "valid" if verify_file(algorithm, message, key, sig) else "invalid"
                except CryptoError as error:
                    actual, detail = "error", str(error)
                matched = actual == expected or (expected == "rejected" and actual in ("invalid", "error"))
                rows.append({"algorithm": algorithm, "case": name, "expected": expected,
                             "actual": actual, "matched": matched, "detail": detail})
                print(f"{'PASS' if matched else 'FAIL'} {algorithm:8} {name}: {actual}")
    write_csv(output / "cases.csv", rows)
    summary = {"total": len(rows), "passed": sum(row["matched"] for row in rows)}
    write_json(output / "summary.json", summary)
    print(f"Kết quả: {summary}; lưu tại {output}")
    return 0 if summary["passed"] == summary["total"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (CryptoError, OSError) as error:
        print(f"LỖI: {error}", file=sys.stderr)
        sys.exit(2)
