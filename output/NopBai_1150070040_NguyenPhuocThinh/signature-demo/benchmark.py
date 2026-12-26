import argparse
import csv
import math
import random
import statistics
import sys
import tempfile
from pathlib import Path
from time import perf_counter_ns

from common import (environment, new_run_dir, sha256_file, write_csv, write_json)
from config import ALGORITHMS, SEED
from crypto import (CryptoError, check_environment, generate_keys, key_sizes,
                    run_openssl, sign_command, verification_result, verify_command)


def positive_integer(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("Phải >= 1")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=positive_integer, default=3)
    parser.add_argument("--iterations", type=positive_integer, default=100)
    parser.add_argument("--warmup", type=positive_integer, default=3)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--sizes", type=positive_integer, nargs="+", default=[1024, 65536, 1048576])
    parser.add_argument("--files", type=Path, nargs="+", help="Dùng tài liệu của bạn thay dữ liệu sinh tự động")
    args = parser.parse_args()
    check_environment()
    output = new_run_dir("results/benchmark")
    metadata = environment()
    metadata.update({
        "configuration": {key: str(value) if isinstance(value, Path) else value
                          for key, value in vars(args).items() if key != "files"},
        "algorithms": ALGORITHMS,
        "measurement": "end-to-end OpenSSL subprocess command latency, milliseconds",
        "limitations": ["VM/host scheduling and CPU frequency affect latency",
                        "Warm filesystem caches; no CPU pinning or forced power mode",
                        "One fresh key pair per algorithm per round; keygen not timed",
                        "No equivalence claim about post-quantum security levels"],
        "status": "running",
    })
    write_json(output / "environment.json", metadata)
    rows, size_rows, round_rows, documents = [], [], [], []
    failed = False
    # Raw CSV được flush sau mỗi phép đo để còn bằng chứng nếu dừng giữa chừng.
    with tempfile.TemporaryDirectory(prefix="signature-benchmark-") as temporary, \
            (output / "raw.csv").open("w", newline="", encoding="utf-8") as raw_file:
        temporary = Path(temporary)
        if args.files:
            seen_hashes = set()
            for index, source in enumerate(args.files):
                if not source.is_file():
                    raise ValueError(f"Không tìm thấy tài liệu: {source}")
                digest = sha256_file(source)
                if digest in seen_hashes:
                    continue  # Loại trùng nội dung, không chỉ trùng tên.
                seen_hashes.add(digest)
                target = temporary / f"document-{index}.bin"
                target.write_bytes(source.read_bytes())
                documents.append((f"file-{index}", target, digest))
        else:
            data_rng = random.Random(args.seed)
            for size in sorted(set(args.sizes)):
                document = temporary / f"synthetic-{size}.bin"
                document.write_bytes(data_rng.randbytes(size))
                documents.append((f"synthetic-{size}", document, sha256_file(document)))
        metadata["documents"] = [{"id": name, "bytes": path.stat().st_size, "sha256": digest}
                                 for name, path, digest in documents]
        write_json(output / "environment.json", metadata)
        order_rng = random.Random(args.seed + 1)
        writer = None
        try:
            for round_number in range(1, args.rounds + 1):
                jobs = [(algorithm, document) for algorithm in ALGORITHMS for document in documents]
                order_rng.shuffle(jobs)
                keys = {algorithm: generate_keys(algorithm, temporary / f"round-{round_number}" / algorithm)
                        for algorithm in ALGORITHMS}
                for algorithm, (private, public) in keys.items():
                    size_rows.append({"round": round_number, "algorithm": algorithm,
                                      **key_sizes(private, public)})
                for job_index, (algorithm, (document_id, document, digest)) in enumerate(jobs):
                    print(f"Round {round_number}/{args.rounds}: {algorithm}, {document_id}", flush=True)
                    private, public = keys[algorithm]
                    signature = temporary / "benchmark.sig"
                    sign_args = sign_command(algorithm, document, private, signature)
                    verify_args = verify_command(algorithm, document, public, signature)
                    for _ in range(args.warmup):
                        run_openssl(sign_args)
                        if not verification_result(run_openssl(verify_args, check=False)):
                            raise CryptoError("Warmup: chữ ký vừa tạo không hợp lệ")
                    for iteration in range(1, args.iterations + 1):
                        for operation, command in (("sign", sign_args), ("verify", verify_args)):
                            start = perf_counter_ns()
                            result = run_openssl(command, check=False)
                            elapsed_ms = (perf_counter_ns() - start) / 1_000_000
                            detail = ""
                            if operation == "sign":
                                success = result.returncode == 0
                                if not success:
                                    detail = result.stderr.decode("utf-8", errors="replace")
                            else:
                                try:
                                    success = verification_result(result)
                                except CryptoError as error:
                                    success, detail = False, str(error)
                            row = {"round": round_number, "job_order": job_index,
                                   "iteration": iteration, "algorithm": algorithm,
                                   "document_id": document_id, "document_bytes": document.stat().st_size,
                                   "document_sha256": digest, "operation": operation,
                                   "latency_ms": elapsed_ms, "success": success,
                                   "exit_code": result.returncode,
                                   "signature_bytes": signature.stat().st_size if signature.exists() else 0,
                                   "detail": detail}
                            if writer is None:
                                writer = csv.DictWriter(raw_file, fieldnames=list(row))
                                writer.writeheader()
                            writer.writerow(row)
                            raw_file.flush()
                            rows.append(row)
                            if not success:
                                raise CryptoError(f"Benchmark thất bại: {algorithm}/{operation}: {detail}")
        except (CryptoError, OSError) as error:
            failed = True
            metadata["error"] = str(error)
            print(f"Dừng do lỗi; giữ kết quả thô: {error}", file=sys.stderr)
        finally:
            metadata["status"] = "failed" if failed else "completed"
            write_json(output / "environment.json", metadata)
            write_csv(output / "key-sizes.csv", size_rows)
    # Summary theo từng lượt giúp nhìn thấy biến động giữa các lượt độc lập.
    for round_number in range(1, args.rounds + 1):
        for algorithm in ALGORITHMS:
            for document_id, _, _ in documents:
                for operation in ("sign", "verify"):
                    selected = [row for row in rows if row["round"] == round_number
                                and row["algorithm"] == algorithm and row["document_id"] == document_id
                                and row["operation"] == operation]
                    values = [row["latency_ms"] for row in selected if row["success"]]
                    if not values:
                        continue
                    ordered = sorted(values)
                    round_rows.append({
                        "round": round_number, "algorithm": algorithm, "document_id": document_id,
                        "operation": operation, "samples": len(values),
                        "failures": sum(not row["success"] for row in selected),
                        "mean_ms": statistics.mean(values), "median_ms": statistics.median(values),
                        "stdev_ms": statistics.stdev(values) if len(values) > 1 else 0,
                        "p95_ms": ordered[math.ceil(0.95 * len(ordered)) - 1],
                        "min_ms": min(values), "max_ms": max(values),
                        "signature_min_bytes": min(row["signature_bytes"] for row in selected),
                        "signature_max_bytes": max(row["signature_bytes"] for row in selected),
                    })
    write_csv(output / "summary.csv", round_rows)
    lines = ["# Benchmark thăm dò", "", "Đơn vị: ms, toàn bộ lệnh OpenSSL CLI. Không phải thời gian lõi thuật toán.",
             "", f"Trạng thái: {'FAILED — kết quả chưa hoàn chỉnh' if failed else 'completed'}", "",
             "| Lượt | Thuật toán | Tài liệu | Phép đo | n | Mean ms | Median ms | SD ms |",
             "|---|---|---|---|---:|---:|---:|---:|"]
    for row in round_rows:
        lines.append(f"| {row['round']} | {row['algorithm']} | {row['document_id']} | {row['operation']} | "
                     f"{row['samples']} | {row['mean_ms']:.3f} | {row['median_ms']:.3f} | {row['stdev_ms']:.3f} |")
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Kết quả: {output}")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (CryptoError, OSError, ValueError) as error:
        print(f"LỖI: {error}", file=sys.stderr)
        sys.exit(2)
