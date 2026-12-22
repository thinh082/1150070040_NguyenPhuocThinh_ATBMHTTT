"""Kiem tra bo vector NIST ML-DSA luu san: checksum, ID va noi dung trung lap."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from common import bam_file
from config import THU_MUC_GOC


def doc_vector(thu_muc):
    """Doc bo vector; dung lai neu checksum hoac ID khong khop.

    Tra ve (de bai, dap an, manifest, ma bam); dap an tra theo (tgId, tcId).
    """
    thu_muc = Path(thu_muc)
    if not (thu_muc / "manifest.json").is_file():
        raise ValueError("Thieu manifest.json trong thu muc vector")
    manifest = json.loads((thu_muc / "manifest.json").read_text(encoding="utf-8"))
    # Manifest khoa checksum; khac byte thi dung, khong am tham doi dataset.
    ma_bam, noi_dung, bang_tra = {}, [], []
    for ten in ("prompt.json", "expectedResults.json"):
        ma_bam[ten] = bam_file(thu_muc / ten)
        if manifest["files"][ten]["sha256"] != ma_bam[ten]:
            raise ValueError(f"Checksum khong khop manifest: {ten}")
        du_lieu = json.loads((thu_muc / ten).read_text(encoding="utf-8-sig"))
        theo_id = {}
        for nhom in du_lieu["testGroups"]:
            for ca in nhom["tests"]:
                ma_ca = (nhom["tgId"], ca["tcId"])
                if ma_ca in theo_id:
                    raise ValueError(f"Trung ID: {ma_ca}")
                theo_id[ma_ca] = ca
        noi_dung.append(du_lieu)
        bang_tra.append(theo_id)
    if bang_tra[0].keys() != bang_tra[1].keys():
        raise ValueError("ID dau vao va dap an khong khop")
    for truong, gia_tri in (("algorithm", "ML-DSA"), ("mode", "sigVer"), ("revision", "FIPS204")):
        if any(du_lieu.get(truong) != gia_tri for du_lieu in noi_dung):
            raise ValueError(f"Sai metadata {truong}")
    if noi_dung[0]["vsId"] != noi_dung[1]["vsId"]:
        raise ValueError("Hai file co vsId khac nhau")
    if any(type(ca.get("testPassed")) is not bool for ca in bang_tra[1].values()):
        raise ValueError("Dap an testPassed phai la boolean")
    return noi_dung[0], bang_tra[1], manifest, ma_bam


def chinh():
    bo_doc = argparse.ArgumentParser(description=__doc__)
    bo_doc.add_argument("--data-dir", dest="thu_muc", type=Path, default=THU_MUC_GOC / "vector-mldsa")
    thu_muc = bo_doc.parse_args().thu_muc
    de_bai, dap_an, _, ma_bam = doc_vector(thu_muc)

    dem = Counter()
    for nhom in de_bai["testGroups"]:
        thong_tin_nhom = {k: v for k, v in nhom.items() if k not in ("tgId", "tests")}
        for ca in nhom["tests"]:
            thong_tin_ca = {k: v for k, v in ca.items() if k != "tcId"}
            dem[json.dumps([thong_tin_nhom, thong_tin_ca], sort_keys=True)] += 1
    so_trung = sum(so_lan - 1 for so_lan in dem.values())

    for ten in ma_bam:
        print(f"Doc file local: {thu_muc / ten}")
    print(f"Checksum OK; {len(de_bai['testGroups'])} nhom; {len(dap_an)} vector; noi dung trung: {so_trung}")
    if so_trung:
        raise ValueError("Co vector trung noi dung; can xu ly truoc khi danh gia")


if __name__ == "__main__":
    try:
        chinh()
    except (OSError, ValueError, KeyError) as loi:
        print(f"LOI: {loi}", file=sys.stderr)
        sys.exit(2)
