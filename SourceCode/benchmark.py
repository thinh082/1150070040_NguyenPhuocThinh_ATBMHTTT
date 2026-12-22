"""Do thoi gian ky/xac minh cua ca lenh OpenSSL CLI, luu CSV tho va thong ke."""

import argparse
import csv
import math
import random
import statistics
import sys
import tempfile
from pathlib import Path
from time import perf_counter_ns

from common import bam_file, ghi_file, lay_moi_truong, tao_thu_muc_chay
from config import HAT_GIONG, THUAT_TOAN
from crypto import LoiMatMa, chay_openssl, doc_ket_qua_xac_minh, kiem_tra_openssl, tao_khoa, tao_lenh


def doc_tham_so():
    def so_nguyen_duong(gia_tri):
        so = int(gia_tri)
        if so < 1:
            raise argparse.ArgumentTypeError("Phai >= 1")
        return so

    bo_doc = argparse.ArgumentParser(description=__doc__)
    bo_doc.add_argument("--rounds", dest="so_luot", type=so_nguyen_duong, default=3)
    bo_doc.add_argument("--iterations", dest="so_lan", type=so_nguyen_duong, default=100)
    bo_doc.add_argument("--warmup", dest="khoi_dong", type=so_nguyen_duong, default=3)
    bo_doc.add_argument("--seed", dest="hat_giong", type=int, default=HAT_GIONG)
    bo_doc.add_argument("--sizes", dest="kich_thuoc", type=so_nguyen_duong, nargs="+",
                        default=[1024, 65536, 1048576])
    bo_doc.add_argument("--files", dest="cac_file", type=Path, nargs="+",
                        help="Dung tai lieu cua ban thay du lieu sinh tu dong")
    return bo_doc.parse_args()


def do_thoi_gian(tham_so, thu_muc_ra, thong_tin):
    """Chuan bi tai lieu, chay toan bo phep do. Tra ve (cac dong tho, ten tai lieu, that bai)."""
    cac_dong, dong_kich_thuoc, tai_lieu = [], [], []
    that_bai = False
    # Raw CSV duoc flush sau moi phep do de con bang chung neu dung giua chung.
    with tempfile.TemporaryDirectory(prefix="signature-benchmark-") as tam, \
            (thu_muc_ra / "raw.csv").open("w", newline="", encoding="utf-8") as file_tho:
        tam = Path(tam)
        if tham_so.cac_file:
            da_gap = set()
            for vi_tri, nguon in enumerate(tham_so.cac_file):
                if not nguon.is_file():
                    raise ValueError(f"Khong tim thay tai lieu: {nguon}")
                ma_bam = bam_file(nguon)
                if ma_bam in da_gap:
                    continue  # Loai trung noi dung, khong chi trung ten.
                da_gap.add(ma_bam)
                dich = tam / f"document-{vi_tri}.bin"
                dich.write_bytes(nguon.read_bytes())
                tai_lieu.append((f"file-{vi_tri}", dich, ma_bam))
        else:
            ngau_nhien_du_lieu = random.Random(tham_so.hat_giong)
            for so_byte in sorted(set(tham_so.kich_thuoc)):
                dich = tam / f"synthetic-{so_byte}.bin"
                dich.write_bytes(ngau_nhien_du_lieu.randbytes(so_byte))
                tai_lieu.append((f"synthetic-{so_byte}", dich, bam_file(dich)))
        thong_tin["documents"] = [{"id": ten, "bytes": duong_dan.stat().st_size, "sha256": ma_bam}
                                  for ten, duong_dan, ma_bam in tai_lieu]
        ghi_file(thu_muc_ra / "environment.json", thong_tin)
        ngau_nhien_thu_tu = random.Random(tham_so.hat_giong + 1)
        chu_ky = tam / "benchmark.sig"
        bo_ghi = None
        try:
            for luot in range(1, tham_so.so_luot + 1):
                cong_viec = [(thuat_toan, muc) for thuat_toan in THUAT_TOAN for muc in tai_lieu]
                ngau_nhien_thu_tu.shuffle(cong_viec)
                cac_khoa = {}
                for thuat_toan in THUAT_TOAN:
                    khoa_rieng, khoa_cong_khai, kich_thuoc_khoa = tao_khoa(
                        thuat_toan, tam / f"round-{luot}" / thuat_toan)
                    cac_khoa[thuat_toan] = khoa_rieng, khoa_cong_khai
                    dong_kich_thuoc.append({"round": luot, "algorithm": thuat_toan, **kich_thuoc_khoa})
                for thu_tu, (thuat_toan, (ten, duong_dan, ma_bam)) in enumerate(cong_viec):
                    print(f"Luot {luot}/{tham_so.so_luot}: {thuat_toan}, {ten}", flush=True)
                    khoa_rieng, khoa_cong_khai = cac_khoa[thuat_toan]
                    lenh_ky = tao_lenh("sign", thuat_toan, duong_dan, khoa_rieng, chu_ky)
                    lenh_xac_minh = tao_lenh("verify", thuat_toan, duong_dan, khoa_cong_khai, chu_ky)
                    for _ in range(tham_so.khoi_dong):
                        chay_openssl(lenh_ky)
                        if not doc_ket_qua_xac_minh(chay_openssl(lenh_xac_minh, kiem_tra=False)):
                            raise LoiMatMa("Khoi dong: chu ky vua tao khong hop le")
                    for lan in range(1, tham_so.so_lan + 1):
                        for phep_do, lenh in (("sign", lenh_ky), ("verify", lenh_xac_minh)):
                            bat_dau = perf_counter_ns()
                            ket_qua = chay_openssl(lenh, kiem_tra=False)
                            do_tre_ms = (perf_counter_ns() - bat_dau) / 1_000_000
                            chi_tiet = ""
                            if phep_do == "sign":
                                thanh_cong = ket_qua.returncode == 0
                                if not thanh_cong:
                                    chi_tiet = ket_qua.stderr.decode("utf-8", errors="replace")
                            else:
                                try:
                                    thanh_cong = doc_ket_qua_xac_minh(ket_qua)
                                except LoiMatMa as loi:
                                    thanh_cong, chi_tiet = False, str(loi)
                            dong = {"round": luot, "job_order": thu_tu,
                                    "iteration": lan, "algorithm": thuat_toan,
                                    "document_id": ten, "document_bytes": duong_dan.stat().st_size,
                                    "document_sha256": ma_bam, "operation": phep_do,
                                    "latency_ms": do_tre_ms, "success": thanh_cong,
                                    "exit_code": ket_qua.returncode,
                                    "signature_bytes": chu_ky.stat().st_size if chu_ky.exists() else 0,
                                    "detail": chi_tiet}
                            if bo_ghi is None:
                                bo_ghi = csv.DictWriter(file_tho, fieldnames=list(dong))
                                bo_ghi.writeheader()
                            bo_ghi.writerow(dong)
                            file_tho.flush()
                            cac_dong.append(dong)
                            if not thanh_cong:
                                raise LoiMatMa(f"Benchmark that bai: {thuat_toan}/{phep_do}: {chi_tiet}")
        except (LoiMatMa, OSError) as loi:
            that_bai = True
            thong_tin["error"] = str(loi)
            print(f"Dung do loi; giu ket qua tho: {loi}", file=sys.stderr)
        finally:
            thong_tin["status"] = "failed" if that_bai else "completed"
            ghi_file(thu_muc_ra / "environment.json", thong_tin)
            ghi_file(thu_muc_ra / "key-sizes.csv", dong_kich_thuoc)
    return cac_dong, [ten for ten, _, _ in tai_lieu], that_bai


def chinh():
    tham_so = doc_tham_so()
    kiem_tra_openssl()
    thu_muc_ra = tao_thu_muc_chay("results/benchmark")
    thong_tin = lay_moi_truong()
    thong_tin.update({
        "configuration": {"rounds": tham_so.so_luot, "iterations": tham_so.so_lan,
                          "warmup": tham_so.khoi_dong, "seed": tham_so.hat_giong,
                          "sizes": tham_so.kich_thuoc},
        "algorithms": THUAT_TOAN,
        "measurement": "end-to-end OpenSSL subprocess command latency, milliseconds",
        "limitations": ["VM/host scheduling and CPU frequency affect latency",
                        "Warm filesystem caches; no CPU pinning or forced power mode",
                        "One fresh key pair per algorithm per round; keygen not timed",
                        "No equivalence claim about post-quantum security levels"],
        "status": "running",
    })
    ghi_file(thu_muc_ra / "environment.json", thong_tin)
    cac_dong, ten_tai_lieu, that_bai = do_thoi_gian(tham_so, thu_muc_ra, thong_tin)

    # Tom tat theo tung luot giup nhin thay bien dong giua cac luot doc lap.
    tom_tat = []
    bao_cao = ["# Benchmark tham do", "",
               "Don vi: ms, toan bo lenh OpenSSL CLI. Khong phai thoi gian loi thuat toan.", "",
               f"Trang thai: {'FAILED - ket qua chua hoan chinh' if that_bai else 'completed'}", "",
               "| Luot | Thuat toan | Tai lieu | Phep do | n | Mean ms | Median ms | SD ms |",
               "|---|---|---|---|---:|---:|---:|---:|"]
    for luot in range(1, tham_so.so_luot + 1):
        for thuat_toan in THUAT_TOAN:
            for ten in ten_tai_lieu:
                for phep_do in ("sign", "verify"):
                    nhom = [dong for dong in cac_dong
                            if (dong["round"], dong["algorithm"], dong["document_id"], dong["operation"])
                            == (luot, thuat_toan, ten, phep_do)]
                    gia_tri = sorted(dong["latency_ms"] for dong in nhom if dong["success"])
                    if not gia_tri:
                        continue
                    trung_binh, trung_vi = statistics.mean(gia_tri), statistics.median(gia_tri)
                    do_lech = statistics.stdev(gia_tri) if len(gia_tri) > 1 else 0
                    cac_kich_thuoc = [dong["signature_bytes"] for dong in nhom]
                    tom_tat.append({
                        "round": luot, "algorithm": thuat_toan, "document_id": ten,
                        "operation": phep_do, "samples": len(gia_tri),
                        "failures": len(nhom) - len(gia_tri),
                        "mean_ms": trung_binh, "median_ms": trung_vi, "stdev_ms": do_lech,
                        "p95_ms": gia_tri[math.ceil(0.95 * len(gia_tri)) - 1],
                        "min_ms": gia_tri[0], "max_ms": gia_tri[-1],
                        "signature_min_bytes": min(cac_kich_thuoc),
                        "signature_max_bytes": max(cac_kich_thuoc),
                    })
                    bao_cao.append(f"| {luot} | {thuat_toan} | {ten} | {phep_do} | {len(gia_tri)} | "
                                   f"{trung_binh:.3f} | {trung_vi:.3f} | {do_lech:.3f} |")
    ghi_file(thu_muc_ra / "summary.csv", tom_tat)
    (thu_muc_ra / "REPORT.md").write_text("\n".join(bao_cao) + "\n", encoding="utf-8")
    print(f"Ket qua: {thu_muc_ra}")
    return 1 if that_bai else 0


if __name__ == "__main__":
    try:
        sys.exit(chinh())
    except (LoiMatMa, OSError, ValueError) as loi:
        print(f"LOI: {loi}", file=sys.stderr)
        sys.exit(2)
