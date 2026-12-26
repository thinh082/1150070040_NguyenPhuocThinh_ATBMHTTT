import argparse
import sys
from pathlib import Path

from common import environment, new_run_dir, sha256_file, write_json
from config import ALGORITHMS
from crypto import (CryptoError, check_environment, generate_keys, key_paths,
                    key_sizes, sign_file, verify_file)


def main():
    parser = argparse.ArgumentParser(description="Demo chữ ký tách rời RSA-PSS / ECDSA / ML-DSA")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Kiểm tra môi trường OpenSSL")
    for command in ("keygen", "sign", "verify"):
        sub = commands.add_parser(command)
        sub.add_argument("--alg", choices=ALGORITHMS, required=True)
        sub.add_argument("--keys-dir", default="keys")
        if command != "keygen":
            sub.add_argument("--file", type=Path, required=True)
            sub.add_argument("--signature", type=Path, help="Mặc định: FILE.ALG.sig")
            if command == "sign":
                sub.add_argument("--private-key", type=Path)
            else:
                sub.add_argument("--public-key", type=Path)
    args = parser.parse_args()
    record = {"command": args.command}
    exit_code = 0
    try:
        record["openssl_version"] = check_environment()
        if args.command == "doctor":
            record["environment"] = environment()
            print(record["openssl_version"])
            print("OK: ML-DSA-44/65/87 khả dụng.")
        else:
            record["algorithm"] = args.alg
            record["configuration"] = ALGORITHMS[args.alg]["description"]
            private, public = key_paths(args.alg, args.keys_dir)
            if args.command == "keygen":
                private, public = generate_keys(args.alg, args.keys_dir)
                record["sizes"] = key_sizes(private, public)
                print(f"Khóa riêng: {private}\nKhóa công khai: {public}")
                print(record["sizes"])
            else:
                signature = args.signature or Path(f"{args.file}.{args.alg}.sig")
                if args.command == "sign":
                    sign_file(args.alg, args.file, args.private_key or private, signature)
                    print(f"Đã ký: {signature} ({signature.stat().st_size} bytes)")
                else:
                    valid = verify_file(args.alg, args.file, args.public_key or public, signature)
                    record["signature_valid"] = valid
                    print("HỢP LỆ" if valid else "KHÔNG HỢP LỆ")
                    exit_code = 0 if valid else 1
                record["document_sha256"] = sha256_file(args.file)
                record["signature_sha256"] = sha256_file(signature)
        record["status"] = "completed"
    except (CryptoError, OSError, ValueError) as error:
        print(f"LỖI: {error}", file=sys.stderr)
        record.update(status="error", error=str(error))
        exit_code = 2
    record["exit_code"] = exit_code
    log_dir = new_run_dir("results/cli")
    write_json(log_dir / "log.json", record)
    print(f"Log: {log_dir / 'log.json'}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
