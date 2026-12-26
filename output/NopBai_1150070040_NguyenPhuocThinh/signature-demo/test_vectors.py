"""Chạy NIST ML-DSA sigVer: chỉ external/pure (tgId 1, 3, 5 ở bộ hiện tại).

Không đọc đáp án để quyết định kết quả OpenSSL. Đáp án chỉ dùng sau xác minh.
Internal/preHash được ghi SKIP, không tính là PASS.
"""

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from common import environment, new_run_dir, sha256_file, write_csv, write_json
from config import ROOT
from crypto import CryptoError, check_environment, run_openssl, verification_result

PARAMETERS = {"ML-DSA-44": (17, 1312), "ML-DSA-65": (18, 1952), "ML-DSA-87": (19, 2592)}


def der(tag, data):
    """Mã hóa tag-length-value DER tối thiểu để đóng gói public key raw."""
    size = len(data)
    if size < 128:
        length = bytes([size])
    else:
        value = size.to_bytes((size.bit_length() + 7) // 8, "big")
        length = bytes([0x80 | len(value)]) + value
    return bytes([tag]) + length + data


def public_key_spki(parameter_set, raw_key):
    # OID: 2.16.840.1.101.3.4.3.17 / .18 / .19; parameters absent.
    oid_suffix, expected_bytes = PARAMETERS[parameter_set]
    if len(raw_key) != expected_bytes:
        raise ValueError(f"Độ dài public key sai: {len(raw_key)} != {expected_bytes}")
    oid = bytes.fromhex("6086480165030403") + bytes([oid_suffix])
    algorithm_identifier = der(0x30, der(0x06, oid))
    bit_string = der(0x03, b"\x00" + raw_key)
    return der(0x30, algorithm_identifier + bit_string)


def index_tests(data):
    indexed = {}
    for group in data["testGroups"]:
        for test in group["tests"]:
            key = (group["tgId"], test["tcId"])
            if key in indexed:
                raise ValueError(f"Trùng ID: {key}")
            indexed[key] = test
    return indexed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "vector-mldsa")
    args = parser.parse_args()
    check_environment()
    prompt_path = args.data_dir / "prompt.json"
    expected_path = args.data_dir / "expectedResults.json"
    prompt = json.loads(prompt_path.read_text(encoding="utf-8-sig"))
    expected = json.loads(expected_path.read_text(encoding="utf-8-sig"))
    for field, value in (("algorithm", "ML-DSA"), ("mode", "sigVer"), ("revision", "FIPS204")):
        if prompt.get(field) != value or expected.get(field) != value:
            raise ValueError(f"Sai metadata {field}")
    if prompt["vsId"] != expected["vsId"]:
        raise ValueError("Hai file có vsId khác nhau")
    inputs, answers = index_tests(prompt), index_tests(expected)
    if inputs.keys() != answers.keys():
        raise ValueError("ID đầu vào và đáp án không khớp")
    if any(type(test.get("testPassed")) is not bool for test in answers.values()):
        raise ValueError("Đáp án testPassed phải là boolean")
    # Manifest khóa checksum; khác byte thì dừng, không âm thầm đổi dataset.
    manifest_path = args.data_dir / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Thiếu manifest.json; dùng prepare_vectors.py để tạo/kiểm tra dữ liệu")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    hashes = {path.name: sha256_file(path) for path in (prompt_path, expected_path)}
    for name, digest in hashes.items():
        if manifest["files"][name]["sha256"] != digest:
            raise ValueError(f"Checksum không khớp manifest: {name}")
    output = new_run_dir("results/vectors")
    write_json(output / "environment.json", environment())
    write_json(output / "data-manifest.json", manifest)
    rows = []
    with tempfile.TemporaryDirectory(prefix="nist-mldsa-") as temporary:
        directory = Path(temporary)
        for group in prompt["testGroups"]:
            supported = (group.get("signatureInterface") == "external"
                         and group.get("preHash") == "pure"
                         and group.get("parameterSet") in PARAMETERS)
            for test in group["tests"]:
                key = (group["tgId"], test["tcId"])
                expected_valid = answers[key]["testPassed"]
                row = {"tgId": key[0], "tcId": key[1], "parameter_set": group.get("parameterSet"),
                       "expected_valid": expected_valid, "actual_valid": "", "status": "SKIP",
                       "detail": "Chỉ hỗ trợ external/pure"}
                if supported:
                    try:
                        context = bytes.fromhex(test["context"])
                        if len(context) > 255:
                            raise ValueError("Context dài hơn 255 bytes")
                        public = directory / "public.der"
                        message = directory / "message.bin"
                        signature = directory / "signature.bin"
                        public.write_bytes(public_key_spki(group["parameterSet"], bytes.fromhex(test["pk"])))
                        message.write_bytes(bytes.fromhex(test["message"]))
                        signature.write_bytes(bytes.fromhex(test["signature"]))
                        # Parse key trước, để lỗi import không bị đếm thành reject đúng.
                        run_openssl(["pkey", "-pubin", "-inform", "DER", "-in", public, "-noout"])
                        command = ["pkeyutl", "-verify", "-rawin", "-pubin", "-keyform", "DER",
                                   "-inkey", public, "-in", message, "-sigfile", signature]
                        if context:
                            command += ["-pkeyopt", f"hexcontext-string:{context.hex()}"]
                        actual = verification_result(run_openssl(command, check=False))
                        row.update(actual_valid=actual, status="PASS" if actual == expected_valid else "FAIL",
                                   detail="")
                    except (CryptoError, ValueError, KeyError, OSError) as error:
                        row.update(status="ERROR", detail=str(error))
                rows.append(row)
    write_csv(output / "vectors.csv", rows)
    counts = dict(Counter(row["status"] for row in rows))
    selected = [row for row in rows if row["status"] != "SKIP"]
    summary = {
        "scope": "ML-DSA sigVer external/pure only; not NIST certification",
        "total_vectors": len(rows), "selected": len(selected), "counts": counts,
        "expected_valid_selected": sum(row["expected_valid"] for row in selected),
        "expected_invalid_selected": sum(not row["expected_valid"] for row in selected),
        "false_accepts": sum(row["actual_valid"] is True and not row["expected_valid"] for row in selected),
        "false_rejects": sum(row["actual_valid"] is False and row["expected_valid"] for row in selected),
        "input_sha256": hashes,
    }
    write_json(output / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Lưu tại: {output}")
    return 0 if selected and not any(row["status"] in ("FAIL", "ERROR") for row in rows) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (CryptoError, OSError, ValueError, KeyError) as error:
        print(f"LỖI: {error}", file=sys.stderr)
        sys.exit(2)
