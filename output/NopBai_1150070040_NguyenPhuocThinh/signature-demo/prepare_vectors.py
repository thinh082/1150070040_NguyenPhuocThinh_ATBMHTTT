/import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from common import sha256_file
from config import ROOT

DATA_DIR = ROOT / "vector-mldsa"
PROMPT_FILE = DATA_DIR / "prompt.json"
EXPECTED_FILE = DATA_DIR / "expectedResults.json"
MANIFEST_FILE = DATA_DIR / "manifest.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()

    prompt_path = args.data_dir / "prompt.json"
    expected_path = args.data_dir / "expectedResults.json"
    manifest_path = args.data_dir / "manifest.json"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for path in (prompt_path, expected_path):
        if sha256_file(path) != manifest["files"][path.name]["sha256"]:
            raise ValueError(f"Checksum sai: {path.name}")

    prompt = json.loads(prompt_path.read_text(encoding="utf-8-sig"))
    expected = json.loads(expected_path.read_text(encoding="utf-8-sig"))

    from test_vectors import index_tests
    inputs, answers = index_tests(prompt), index_tests(expected)
    if inputs.keys() != answers.keys():
        raise ValueError("Hai file không khớp ID")

    fingerprints = Counter()
    for group in prompt["testGroups"]:
        for test in group["tests"]:
            content = {
                "group": {k: v for k, v in group.items() if k not in ("tgId", "tests")},
                "test": {k: v for k, v in test.items() if k != "tcId"},
            }
            fingerprints[json.dumps(content, sort_keys=True)] += 1
    duplicates = sum(count - 1 for count in fingerprints.values())

    print(f"Đọc file local: {prompt_path}")
    print(f"Đọc file local: {expected_path}")
    print(f"Checksum OK; {len(prompt['testGroups'])} nhóm; {len(inputs)} vector; duplicate content: {duplicates}")
    if duplicates:
        raise ValueError("Có vector trùng nội dung; cần xử lý trước khi đánh giá")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        print(f"LỖI: {error}", file=sys.stderr)
        sys.exit(2)
