#!/usr/bin/env python3
"""Run time-sliced metadata searches for Tephritidae new-species literature."""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

from oa_pdf_harvester import (
    Record,
    crossref_records,
    europepmc_records,
    merge_records,
    openalex_records,
    write_doi_list,
    write_records_csv,
)


DEFAULT_QUERIES = [
    "Tephritidae sp. nov.",
    "Tephritidae n. sp.",
    "Tephritidae new species",
    "Diptera Tephritidae sp. nov.",
    "Diptera Tephritidae new species",
    "tephritid new species",
    "Trypetidae sp. nov.",
    "Trypetidae n. sp.",
    "Trypetidae new species",
]

DEFAULT_SLICES = [
    ("1850", "1899"),
    ("1900", "1919"),
    ("1920", "1939"),
    ("1940", "1959"),
    ("1960", "1979"),
    ("1980", "1999"),
    ("2000", "2009"),
    ("2010", "2019"),
    ("2020", "2026"),
]


def append_progress(path: Path, row: dict[str, str | int]) -> None:
    exists = path.exists() and path.stat().st_size > 0
    with path.open("a", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["year_from", "year_to", "query", "source", "records", "status", "message"])
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def parse_slices(values: list[str]) -> list[tuple[str, str]]:
    if not values:
        return DEFAULT_SLICES
    out = []
    for value in values:
        if "-" not in value:
            raise SystemExit(f"Invalid slice {value!r}; expected YYYY-YYYY")
        start, end = value.split("-", 1)
        out.append((start.strip(), end.strip()))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Time-sliced Tephritidae new-species metadata search.")
    parser.add_argument("--output", required=True)
    parser.add_argument("--query", action="append", default=[], help="Override/add query. Repeatable.")
    parser.add_argument("--slice", action="append", default=[], help="Year slice YYYY-YYYY. Repeatable.")
    parser.add_argument("--sources", nargs="+", default=["openalex", "crossref", "europepmc"], choices=["openalex", "crossref", "europepmc"])
    parser.add_argument("--max-results", type=int, default=2000)
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--email", default="")
    parser.add_argument("--page-delay", type=float, default=0.5)
    parser.add_argument("--slice-delay", type=float, default=2.0)
    args = parser.parse_args()

    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    progress_path = output / "slice_progress.csv"
    queries = args.query or DEFAULT_QUERIES
    slices = parse_slices(args.slice)
    all_records: list[Record] = []

    for year_from, year_to in slices:
        for query in queries:
            print(f"[slice] {year_from}-{year_to} {query}", flush=True)
            if "openalex" in args.sources:
                try:
                    records = openalex_records(
                        query,
                        args.max_results,
                        args.timeout,
                        args.email,
                        year_from,
                        year_to,
                        page_delay=args.page_delay,
                    )
                    all_records.extend(records)
                    append_progress(progress_path, {"year_from": year_from, "year_to": year_to, "query": query, "source": "openalex", "records": len(records), "status": "ok", "message": ""})
                    print(f"  openalex: {len(records)}", flush=True)
                except Exception as exc:
                    append_progress(progress_path, {"year_from": year_from, "year_to": year_to, "query": query, "source": "openalex", "records": 0, "status": "failed", "message": str(exc)})
                    print(f"  openalex failed: {exc}", file=sys.stderr, flush=True)
            if "crossref" in args.sources:
                try:
                    records = crossref_records(
                        query,
                        args.max_results,
                        args.timeout,
                        args.email,
                        year_from,
                        year_to,
                        page_delay=args.page_delay,
                    )
                    all_records.extend(records)
                    append_progress(progress_path, {"year_from": year_from, "year_to": year_to, "query": query, "source": "crossref", "records": len(records), "status": "ok", "message": ""})
                    print(f"  crossref: {len(records)}", flush=True)
                except Exception as exc:
                    append_progress(progress_path, {"year_from": year_from, "year_to": year_to, "query": query, "source": "crossref", "records": 0, "status": "failed", "message": str(exc)})
                    print(f"  crossref failed: {exc}", file=sys.stderr, flush=True)
            if "europepmc" in args.sources:
                try:
                    records = europepmc_records(
                        query,
                        args.max_results,
                        args.timeout,
                        args.email,
                        year_from,
                        year_to,
                        page_delay=args.page_delay,
                    )
                    all_records.extend(records)
                    append_progress(progress_path, {"year_from": year_from, "year_to": year_to, "query": query, "source": "europepmc", "records": len(records), "status": "ok", "message": ""})
                    print(f"  europepmc: {len(records)}", flush=True)
                except Exception as exc:
                    append_progress(progress_path, {"year_from": year_from, "year_to": year_to, "query": query, "source": "europepmc", "records": 0, "status": "failed", "message": str(exc)})
                    print(f"  europepmc failed: {exc}", file=sys.stderr, flush=True)
            time.sleep(args.slice_delay)

    records = merge_records(all_records)
    write_records_csv(output / "records.csv", records)
    write_doi_list(output / "doi_list.txt", records)
    summary = {
        "records": len(records),
        "doi_count": len({record.doi for record in records if record.doi}),
        "records_with_candidate_pdf_url": sum(1 for record in records if record.pdf_urls),
        "queries": queries,
        "slices": [f"{start}-{end}" for start, end in slices],
        "output": str(output),
        "mode": "time_sliced_search_only",
    }
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[done] {json.dumps(summary, ensure_ascii=False)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
