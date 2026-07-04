#!/usr/bin/env python3
"""Split records.csv into chunks containing only records with candidate PDF URLs."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Split candidate-PDF records into chunk CSV files.")
    parser.add_argument("--records", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--chunks", type=int, default=6)
    args = parser.parse_args()

    records_path = Path(args.records).resolve()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)

    with records_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = [row for row in reader if (row.get("pdf_urls") or "").strip()]

    chunk_paths = []
    chunk_size = max(1, (len(rows) + args.chunks - 1) // args.chunks)
    for index in range(args.chunks):
        chunk = rows[index * chunk_size : (index + 1) * chunk_size]
        if not chunk:
            continue
        path = output / f"records_pdf_candidates_chunk_{index + 1:02d}.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(chunk)
        chunk_paths.append(str(path))

    summary = {
        "records_with_candidate_pdf_url": len(rows),
        "chunks": len(chunk_paths),
        "chunk_size": chunk_size,
        "paths": chunk_paths,
    }
    (output / "split_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
