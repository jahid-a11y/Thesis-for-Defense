#!/usr/bin/env python3
"""Scan 02_Literature/papers/ recursively for local PDFs, compute SHA-256 hashes, and update manifest."""

from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS_DIR = ROOT / "02_Literature" / "papers"
PAPERS_CSV = ROOT / "02_Literature" / "papers.csv"
MANIFEST_OUT = ROOT / "02_Literature" / "searches" / "local_pdf_inventory.csv"


def sha256_file(path: Path) -> str:
    """Compute streaming SHA-256 hex digest for a PDF file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_paper_lookup() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """Index papers.csv by normalized FullTextPath and by PaperID."""
    by_path: dict[str, tuple[str, str]] = {}
    by_id: dict[str, str] = {}
    if not PAPERS_CSV.is_file():
        return by_path, by_id
    with PAPERS_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            pid = (row.get("PaperID") or "").strip()
            rstat = (row.get("ReadingStatus") or "").strip()
            ft = (row.get("FullTextPath") or "").strip().replace("\\", "/")
            if pid:
                by_id[pid] = rstat
            if ft and pid:
                by_path[ft] = (pid, rstat)
    return by_path, by_id


def main() -> int:
    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(PAPERS_DIR.rglob("*.pdf"))
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    by_path, by_id = load_paper_lookup()

    with MANIFEST_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Bytes", "SHA256", "MatchedPaperID", "QueryGroup", "RelativePath", "ReadingStatus"])
        for pdf in pdfs:
            rel_repo = pdf.relative_to(ROOT).as_posix()
            rel_papers = pdf.relative_to(PAPERS_DIR)
            query_group = rel_papers.parts[0] if len(rel_papers.parts) > 1 else "Root"

            matched_id = "PendingScreening"
            reading_status = "Unregistered"
            if rel_repo in by_path:
                matched_id, reading_status = by_path[rel_repo]
            else:
                m = re.match(r"^(P\d{4})_", pdf.name)
                if m and m.group(1) in by_id:
                    matched_id = m.group(1)
                    reading_status = by_id[matched_id]

            w.writerow([
                pdf.name,
                pdf.stat().st_size,
                sha256_file(pdf),
                matched_id,
                query_group,
                rel_repo,
                reading_status,
            ])

    print(
        f"[INFO] Found {len(pdfs)} PDF(s) under {PAPERS_DIR.relative_to(ROOT)}. "
        f"Manifest written to {MANIFEST_OUT.relative_to(ROOT)}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
