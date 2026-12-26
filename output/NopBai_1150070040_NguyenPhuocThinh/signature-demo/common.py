"""Tiện ích lưu bằng chứng. Không ghi khóa bí mật hoặc nội dung file vào log."""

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


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        if rows:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def new_run_dir(parent):
    # Mỗi lần chạy một thư mục mới, không ghi đè kết quả cũ.
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    path = Path(parent) / name
    path.mkdir(parents=True, exist_ok=False)
    return path


def environment():
    def output(command):
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            return (result.stdout + result.stderr).strip()
        except (OSError, subprocess.TimeoutExpired) as error:
            return str(error)

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "os": platform.platform(),
        "machine": platform.machine(),
        "python": sys.version,
        "openssl_path": str(OPENSSL),
        "openssl_version": output([OPENSSL, "version", "-a"]),
        "providers": output([OPENSSL, "list", "-providers"]),
        "cpu": output(["lscpu"]) if sys.platform.startswith("linux") else platform.processor(),
        "memory": output(["free", "-b"]) if sys.platform.startswith("linux") else "not collected",
        "git_commit": output(["git", "rev-parse", "HEAD"]),
        "git_status": output(["git", "status", "--porcelain"]),
        "openssl_environment": {name: os.environ.get(name) for name in
                                ("OPENSSL_CONF", "OPENSSL_MODULES", "OPENSSL_ENGINES")},
    }
