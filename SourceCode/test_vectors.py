"""Chay NIST ML-DSA sigVer: chi external/pure (tgId 1, 3, 5 o bo hien tai).

Khong doc dap an de quyet dinh ket qua OpenSSL. Dap an chi dung sau xac minh.
Internal/preHash duoc ghi SKIP, khong tinh la PASS.
"""

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from common import ghi_file, lay_moi_truong, tao_thu_muc_chay
from config import THU_MUC_GOC
from crypto import LoiMatMa, chay_openssl, doc_ket_qua_xac_minh, kiem_tra_openssl
from prepare_vectors import doc_vector

# Bo tham so: (byte cuoi cua OID, do dai khoa cong khai raw).
BO_THAM_SO = {"ML-DSA-44": (17, 1312), "ML-DSA-65": (18, 1952), "ML-DSA-87": (19, 2592)}


def dong_goi_khoa(bo_tham_so, khoa_raw):
    """Dong goi khoa cong khai raw thanh SPKI DER de OpenSSL doc duoc."""
    def ma_hoa_der(the, du_lieu):
        # Tag-length-value DER toi thieu.
        do_dai = len(du_lieu)
        if do_dai < 128:
            return bytes([the, do_dai]) + du_lieu
        gia_tri = do_dai.to_bytes((do_dai.bit_length() + 7) // 8, "big")
        return bytes([the, 0x80 | len(gia_tri)]) + gia_tri + du_lieu

    # OID: 2.16.840.1.101.3.4.3.17 / .18 / .19; khong co truong parameters.
    duoi_oid, so_byte = BO_THAM_SO[bo_tham_so]
    if len(khoa_raw) != so_byte:
        raise ValueError(f"Do dai public key sai: {len(khoa_raw)} != {so_byte}")
    oid = bytes.fromhex("6086480165030403") + bytes([duoi_oid])
    return ma_hoa_der(0x30, ma_hoa_der(0x30, ma_hoa_der(0x06, oid)) + ma_hoa_der(0x03, b"\x00" + khoa_raw))


def chinh():
    bo_doc = argparse.ArgumentParser(description=__doc__)
    bo_doc.add_argument("--data-dir", dest="thu_muc", type=Path, default=THU_MUC_GOC / "vector-mldsa")
    tham_so = bo_doc.parse_args()
    kiem_tra_openssl()
    de_bai, dap_an, manifest, ma_bam = doc_vector(tham_so.thu_muc)
    thu_muc_ra = tao_thu_muc_chay("results/vectors")
    ghi_file(thu_muc_ra / "environment.json", lay_moi_truong())
    ghi_file(thu_muc_ra / "data-manifest.json", manifest)
    cac_dong = []
    with tempfile.TemporaryDirectory(prefix="nist-mldsa-") as tam:
        khoa, van_ban, chu_ky = (Path(tam) / ten for ten in ("public.der", "message.bin", "signature.bin"))
        for nhom in de_bai["testGroups"]:
            ho_tro = (nhom.get("signatureInterface") == "external"
                      and nhom.get("preHash") == "pure"
                      and nhom.get("parameterSet") in BO_THAM_SO)
            for ca in nhom["tests"]:
                mong_doi = dap_an[nhom["tgId"], ca["tcId"]]["testPassed"]
                dong = {"tgId": nhom["tgId"], "tcId": ca["tcId"], "parameter_set": nhom.get("parameterSet"),
                        "expected_valid": mong_doi, "actual_valid": "", "status": "SKIP",
                        "detail": "Chi ho tro external/pure"}
                cac_dong.append(dong)
                if not ho_tro:
                    continue
                try:
                    ngu_canh = bytes.fromhex(ca["context"])
                    if len(ngu_canh) > 255:
                        raise ValueError("Context dai hon 255 bytes")
                    khoa.write_bytes(dong_goi_khoa(nhom["parameterSet"], bytes.fromhex(ca["pk"])))
                    van_ban.write_bytes(bytes.fromhex(ca["message"]))
                    chu_ky.write_bytes(bytes.fromhex(ca["signature"]))
                    # Doc khoa truoc, de loi import khong bi dem thanh tu choi dung.
                    chay_openssl(["pkey", "-pubin", "-inform", "DER", "-in", khoa, "-noout"])
                    lenh = ["pkeyutl", "-verify", "-rawin", "-pubin", "-keyform", "DER",
                            "-inkey", khoa, "-in", van_ban, "-sigfile", chu_ky]
                    if ngu_canh:
                        lenh += ["-pkeyopt", f"hexcontext-string:{ngu_canh.hex()}"]
                    thuc_te = doc_ket_qua_xac_minh(chay_openssl(lenh, kiem_tra=False))
                    dong.update(actual_valid=thuc_te, status="PASS" if thuc_te == mong_doi else "FAIL", detail="")
                except (LoiMatMa, ValueError, KeyError, OSError) as loi:
                    dong.update(status="ERROR", detail=str(loi))
    ghi_file(thu_muc_ra / "vectors.csv", cac_dong)
    da_chon = [dong for dong in cac_dong if dong["status"] != "SKIP"]
    tom_tat = {
        "scope": "ML-DSA sigVer external/pure only; not NIST certification",
        "total_vectors": len(cac_dong), "selected": len(da_chon),
        "counts": dict(Counter(dong["status"] for dong in cac_dong)),
        "expected_valid_selected": sum(dong["expected_valid"] for dong in da_chon),
        "expected_invalid_selected": sum(not dong["expected_valid"] for dong in da_chon),
        "false_accepts": sum(dong["actual_valid"] is True and not dong["expected_valid"] for dong in da_chon),
        "false_rejects": sum(dong["actual_valid"] is False and dong["expected_valid"] for dong in da_chon),
        "input_sha256": ma_bam,
    }
    ghi_file(thu_muc_ra / "summary.json", tom_tat)
    print(json.dumps(tom_tat, ensure_ascii=False, indent=2))
    print(f"Luu tai: {thu_muc_ra}")
    return 0 if da_chon and all(dong["status"] == "PASS" for dong in da_chon) else 1


if __name__ == "__main__":
    try:
        sys.exit(chinh())
    except (LoiMatMa, OSError, ValueError, KeyError) as loi:
        print(f"LOI: {loi}", file=sys.stderr)
        sys.exit(2)
