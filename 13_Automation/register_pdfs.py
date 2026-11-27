#!/usr/bin/env python3
"""Scan 02_Literature/papers/ for user-supplied PDFs, compute SHA-256 hashes, and update manifest."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS_DIR = ROOT / "02_Literature" / "papers"
MANIFEST_OUT = ROOT / "02_Literature" / "searches" / "local_pdf_inventory.csv"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(PAPERS_DIR.glob("*.pdf"))
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)

    with MANIFEST_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Bytes", "SHA256", "MatchedPaperID"])
        for pdf in pdfs:
            w.writerow([pdf.name, pdf.stat().st_size, sha256_file(pdf), "PendingScreening"])

    print(f"[INFO] Found {len(pdfs)} PDF(s) in {PAPERS_DIR.relative_to(ROOT)}. Manifest written to {MANIFEST_OUT.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
