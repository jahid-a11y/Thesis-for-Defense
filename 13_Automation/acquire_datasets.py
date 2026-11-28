#!/usr/bin/env python3
"""Acquire authorized public datasets (DS0001-DS0003) read-only and log SHA-256 + row/col manifests."""

from __future__ import annotations

import csv
import gzip
import hashlib
import os
import stat
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_ROOT = ROOT / "03_Datasets" / "raw"
MANIFEST_ROOT = ROOT / "03_Datasets" / "manifests"

SPECS = [
    {
        "dataset_id": "DS0001",
        "folder": "DS0001_brca_metabric",
        "files": [
            ("LICENSE", "https://raw.githubusercontent.com/cBioPortal/datahub/master/public/brca_metabric/LICENSE", "text"),
            ("meta_study.txt", "https://raw.githubusercontent.com/cBioPortal/datahub/master/public/brca_metabric/meta_study.txt", "text"),
            ("data_clinical_patient.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_metabric/data_clinical_patient.txt", "cbioportal_tsv"),
            ("data_clinical_sample.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_metabric/data_clinical_sample.txt", "cbioportal_tsv"),
            ("data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_metabric/data_mrna_illumina_microarray_zscores_ref_diploid_samples.txt", "cbioportal_tsv"),
            ("data_cna.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_metabric/data_cna.txt", "cbioportal_tsv"),
        ],
    },
    {
        "dataset_id": "DS0002",
        "folder": "DS0002_brca_tcga_pancan_2018",
        "files": [
            ("LICENSE", "https://raw.githubusercontent.com/cBioPortal/datahub/master/public/brca_tcga_pan_can_atlas_2018/LICENSE", "text"),
            ("meta_study.txt", "https://raw.githubusercontent.com/cBioPortal/datahub/master/public/brca_tcga_pan_can_atlas_2018/meta_study.txt", "text"),
            ("data_clinical_patient.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_tcga_pan_can_atlas_2018/data_clinical_patient.txt", "cbioportal_tsv"),
            ("data_clinical_sample.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_tcga_pan_can_atlas_2018/data_clinical_sample.txt", "cbioportal_tsv"),
            ("data_mrna_seq_v2_rsem_zscores_ref_diploid_samples.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_tcga_pan_can_atlas_2018/data_mrna_seq_v2_rsem_zscores_ref_diploid_samples.txt", "cbioportal_tsv"),
            ("data_cna.txt", "https://media.githubusercontent.com/media/cBioPortal/datahub/master/public/brca_tcga_pan_can_atlas_2018/data_cna.txt", "cbioportal_tsv"),
        ],
    },
    {
        "dataset_id": "DS0003",
        "folder": "DS0003_scanb_gse96058",
        "files": [
            ("GSE96058-GPL11154_series_matrix.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96058/matrix/GSE96058-GPL11154_series_matrix.txt.gz", "geo_matrix_gz"),
            ("GSE96058-GPL18573_series_matrix.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96058/matrix/GSE96058-GPL18573_series_matrix.txt.gz", "geo_matrix_gz"),
            ("GSE96058_gene_expression_3273_samples_and_136_replicates_transformed.csv.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96058/suppl/GSE96058_gene_expression_3273_samples_and_136_replicates_transformed.csv.gz", "csv_gz"),
        ],
    },
]


def download_file(url: str, dest: Path) -> None:
    import time

    dest.parent.mkdir(parents=True, exist_ok=True)
    head_req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(head_req, timeout=30) as r:
        total = int(r.headers.get("Content-Length") or 0)
        accept_ranges = r.headers.get("Accept-Ranges", "").lower()

    if dest.exists() and dest.stat().st_size > 0 and total and dest.stat().st_size == total:
        print(f"[SKIP] Already verified size: {dest.name} ({dest.stat().st_size:,} B)", flush=True)
        return
    if dest.exists():
        os.chmod(dest, stat.S_IWRITE | stat.S_IREAD)

    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, 13):
        existing = tmp.stat().st_size if tmp.exists() else 0
        if total and existing > total:
            tmp.unlink(missing_ok=True)
            existing = 0
        headers = {"User-Agent": "Mozilla/5.0"}
        use_resume = existing > 0 and total > 0 and accept_ranges == "bytes"
        if use_resume:
            headers["Range"] = f"bytes={existing}-"
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                status = getattr(resp, "status", 200)
                mode = "ab" if (use_resume and status == 206) else "wb"
                got = existing if mode == "ab" else 0
                if mode == "ab":
                    print(f"  [RESUME attempt {attempt}] {dest.name} from {got/1024/1024:.1f}/{total/1024/1024:.1f} MB", flush=True)
                last_pct = int(got * 100 / total) if total else -10
                with tmp.open(mode) as out:
                    while True:
                        chunk = resp.read(1024 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)
                        got += len(chunk)
                        if total:
                            pct = int(got * 100 / total)
                            if pct >= last_pct + 10 or got == total:
                                print(f"  [DL] {dest.name}: {got/1024/1024:.1f}/{total/1024/1024:.1f} MB ({pct}%)", flush=True)
                                last_pct = pct
            if total and tmp.stat().st_size != total:
                raise IOError(f"Incomplete download for {dest.name}: got {tmp.stat().st_size} vs {total}")
            tmp.replace(dest)
            return
        except Exception as exc:
            if attempt == 12:
                raise
            print(f"  [WARN attempt {attempt}] {dest.name}: {exc} -> retrying in {min(attempt*3, 15)}s...", flush=True)
            time.sleep(min(attempt * 3, 15))


def inspect_file(path: Path, kind: str) -> tuple[str, int, int | None, int | None]:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for blk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(blk)
    digest = h.hexdigest().upper()
    nbytes = path.stat().st_size

    nrows: int | None = None
    ncols: int | None = None
    if kind == "cbioportal_tsv":
        with path.open("r", encoding="utf-8", errors="replace") as f:
            header_seen = False
            cnt = 0
            for line in f:
                if line.startswith("#"):
                    continue
                if not header_seen:
                    ncols = len(line.rstrip("\r\n").split("\t"))
                    header_seen = True
                else:
                    if line.strip():
                        cnt += 1
            nrows = cnt
    elif kind == "csv_gz":
        with gzip.open(path, "rt", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            ncols = len(header) if header else 0
            nrows = sum(1 for row in reader if row)
    elif kind == "geo_matrix_gz":
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
            sample_chars = 0
            for line in f:
                if line.startswith("!Sample_geo_accession"):
                    ncols = len(line.rstrip("\r\n").split("\t")) - 1
                elif line.startswith("!Sample_characteristics_ch1"):
                    sample_chars += 1
            nrows = sample_chars
    elif kind == "text":
        with path.open("r", encoding="utf-8", errors="replace") as f:
            nrows = sum(1 for _ in f)
    os.chmod(path, stat.S_IREAD)
    return digest, nbytes, nrows, ncols


def main() -> int:
    MANIFEST_ROOT.mkdir(parents=True, exist_ok=True)
    targets = set(sys.argv[1:]) if len(sys.argv) > 1 else {s["dataset_id"] for s in SPECS}
    for spec in SPECS:
        dsid = spec["dataset_id"]
        if dsid not in targets:
            continue
        print(f"=== Acquiring {dsid} ({spec['folder']}) ===", flush=True)
        out_dir = RAW_ROOT / spec["folder"]
        rows = []
        for fname, url, kind in spec["files"]:
            dest = out_dir / fname
            download_file(url, dest)
            digest, nbytes, nrows, ncols = inspect_file(dest, kind)
            rows.append({
                "DatasetID": dsid,
                "FileName": fname,
                "SourceURL": url,
                "Kind": kind,
                "Bytes": nbytes,
                "SHA256": digest,
                "DataRowCount": "" if nrows is None else nrows,
                "ColCount": "" if ncols is None else ncols,
                "ReadOnlyLocked": "True",
            })
            print(f"  [OK] {fname}: {nbytes:,} B | rows={nrows} | cols={ncols} | sha256={digest[:12]}...", flush=True)
        mpath = MANIFEST_ROOT / f"{dsid}_files.csv"
        with mpath.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["DatasetID", "FileName", "SourceURL", "Kind", "Bytes", "SHA256", "DataRowCount", "ColCount", "ReadOnlyLocked"])
            w.writeheader()
            w.writerows(rows)
        mh = hashlib.sha256(mpath.read_bytes()).hexdigest().upper()
        print(f"Manifest written: {mpath.relative_to(ROOT)} (SHA256={mh})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
