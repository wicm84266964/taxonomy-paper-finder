#!/usr/bin/env python3
"""Curate Tephritidae new-species candidates from harvester records."""

from __future__ import annotations

import argparse
import csv
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Iterable


DERIVED_JOURNAL_RE = re.compile(r"(Zenodo|Global Biodiversity Information Facility|Catalogue of Life|Open MIND)", re.I)
DERIVED_TITLE_RE = re.compile(r"^\s*(FIGURE|FIGURES|TABLE|TABLES|APPENDIX|APPENDICES|ERRATUM|CORRIGENDUM)\b", re.I)
FAMILY_RE = re.compile(r"(\bTephritidae\b|\bTrypetidae\b|\btephritid\b|fruit\s+fl(?:y|ies))", re.I)
NEW_RE = re.compile(
    r"(sp\.\s*n(?:ov)?\.?|spp\.\s*nov\.|sp\.\s*n\.|n\.\s*sp\.|nov\.\s*sp\.|"
    r"species\s+nova|new\s+species|new\s+taxa?|new\s+taxon|new\s+genus|gen\.\s*nov\.|"
    r"description\s+of\s+(?:a\s+)?new)",
    re.I,
)
CONTEXT_ONLY_RE = re.compile(r"\b(parasitoid|pathogen|mimicking|reared from)\b", re.I)
NON_DESCRIPTION_RE = re.compile(r"\b(genomic data reveal|mtDNA barcode|barcode diagnostics|species complex)\b", re.I)
NON_TEPH_CONTEXT_RE = re.compile(
    r"\b(Hymenoptera|Braconidae|Ichneumonidae|Syrphidae|Tipulidae|Culicidae|Coleoptera|"
    r"Lepidoptera|Hemiptera|Orchidaceae|Ascomycota|Laboulbeniales|Pseudomonas|Streptomyces|"
    r"Flavobacterium|Mycoplasma|Haladaptatus|Halomicrococcus|Variovorax|Maribacter|Aquimarina|"
    r"Halobellus|Halosimplex|Halovenus)\b",
    re.I,
)


COMMON_TEPHRITIDAE_GENERA = {
    "Acanthiophilus",
    "Acidia",
    "Acidiella",
    "Acidoxantha",
    "Aciurina",
    "Anastrepha",
    "Bactrocera",
    "Campiglossa",
    "Carpomya",
    "Carpomyia",
    "Ceratitis",
    "Dacus",
    "Euaresta",
    "Euphranta",
    "Goniglossum",
    "Neaspilota",
    "Procecidochares",
    "Rhagoletis",
    "Terellia",
    "Tephritis",
    "Toxotrypana",
    "Trupanea",
    "Trypana",
    "Trypeta",
    "Urophora",
    "Zeugodacus",
}


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "taxonomy-pdf-harvest/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_tephritidae_genera(cache_path: Path) -> list[str]:
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))

    family = get_json(
        "https://api.gbif.org/v1/species/match?"
        + urllib.parse.urlencode({"name": "Tephritidae", "rank": "FAMILY"})
    )
    family_key = family["usageKey"]
    children = get_json(
        f"https://api.gbif.org/v1/species/{family_key}/children?"
        + urllib.parse.urlencode({"rank": "GENUS", "limit": 1000, "offset": 0})
    )
    genera = {
        (row.get("canonicalName") or row.get("scientificName") or "").split()[0]
        for row in children.get("results", [])
        if row.get("canonicalName") or row.get("scientificName")
    }
    genera.update(COMMON_TEPHRITIDAE_GENERA)
    genera = sorted(g for g in genera if re.match(r"^[A-Z][A-Za-z-]+$", g))
    cache_path.write_text(json.dumps(genera, ensure_ascii=False, indent=2), encoding="utf-8")
    return genera


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def read_records(paths: Iterable[Path]) -> tuple[list[dict[str, str]], list[str]]:
    rows: list[dict[str, str]] = []
    fields: list[str] = []
    for path in paths:
        if not path.exists():
            continue
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames:
                for field in reader.fieldnames:
                    if field not in fields:
                        fields.append(field)
            rows.extend(dict(row) for row in reader)
    return rows, fields


def dedup_rows(rows: Iterable[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[tuple[str, str] | tuple[str, str, str, str]] = set()
    out: list[dict[str, str]] = []
    for row in rows:
        doi = (row.get("doi") or "").strip().lower()
        if doi:
            key: tuple[str, str] | tuple[str, str, str, str] = ("doi", doi)
        else:
            title_key = re.sub(r"\W+", "", (row.get("title") or "").lower())
            key = ("title", title_key, row.get("year") or "", (row.get("journal") or "").lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(row)
    return out


def year_stats(rows: list[dict[str, str]]) -> dict[str, int | None]:
    years = []
    for row in rows:
        year = (row.get("year") or "")[:4]
        if year.isdigit():
            years.append(int(year))
    return {
        "min": min(years) if years else None,
        "max": max(years) if years else None,
        "with_year": len(years),
        "without_year": len(rows) - len(years),
    }


def curate(rows: list[dict[str, str]], genera: list[str]) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    genus_re = re.compile(r"\b(" + "|".join(re.escape(g) for g in sorted(genera, key=len, reverse=True)) + r")\b")
    primary: list[dict[str, str]] = []
    derived: list[dict[str, str]] = []
    review: list[dict[str, str]] = []

    for row in rows:
        title = clean_text(row.get("title", ""))
        journal = row.get("journal") or ""
        if not NEW_RE.search(title):
            continue
        matched_genera = sorted(set(match.group(1) for match in genus_re.finditer(title)))
        has_family = bool(FAMILY_RE.search(title))
        if not has_family and not matched_genera:
            continue

        row = dict(row)
        row["matched_tephritidae_genera"] = " | ".join(matched_genera)
        if DERIVED_TITLE_RE.search(title) or DERIVED_JOURNAL_RE.search(journal):
            derived.append(row)
            continue
        if NON_DESCRIPTION_RE.search(title):
            review.append(row)
            continue
        if CONTEXT_ONLY_RE.search(title) and NON_TEPH_CONTEXT_RE.search(title):
            review.append(row)
            continue
        primary.append(row)

    return dedup_rows(primary), dedup_rows(derived), dedup_rows(review)


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    for extra in ["matched_tephritidae_genera"]:
        if extra not in fields:
            fields.append(extra)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def main() -> int:
    parser = argparse.ArgumentParser(description="Curate Tephritidae new-species candidates from records.csv files.")
    parser.add_argument("--output", required=True, help="Output folder for curated CSV files.")
    parser.add_argument("--records", nargs="+", required=True, help="Input records.csv files.")
    args = parser.parse_args()

    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    records = [Path(path).resolve() for path in args.records]
    rows, fields = read_records(records)
    genera = load_tephritidae_genera(output / "gbif_tephritidae_genera.json")
    primary, derived, review = curate(rows, genera)

    write_csv(output / "records_tephritidae_new_species_primary_candidates.csv", primary, fields.copy())
    write_csv(output / "records_tephritidae_new_species_derived_database_or_figures.csv", derived, fields.copy())
    write_csv(output / "records_tephritidae_new_species_context_review.csv", review, fields.copy())

    summary = {
        "input_records": len(rows),
        "gbif_tephritidae_genera_count": len(genera),
        "primary_candidates_dedup": len(primary),
        "primary_candidates_doi": sum(1 for row in primary if (row.get("doi") or "").strip()),
        "primary_candidates_candidate_pdf": sum(1 for row in primary if (row.get("pdf_urls") or "").strip()),
        "primary_candidates_years": year_stats(primary),
        "derived_database_or_figures": len(derived),
        "context_review": len(review),
        "inputs": [str(path) for path in records],
        "outputs": {
            "primary_candidates": str((output / "records_tephritidae_new_species_primary_candidates.csv").resolve()),
            "derived": str((output / "records_tephritidae_new_species_derived_database_or_figures.csv").resolve()),
            "context_review": str((output / "records_tephritidae_new_species_context_review.csv").resolve()),
            "genera": str((output / "gbif_tephritidae_genera.json").resolve()),
        },
    }
    (output / "tephritidae_new_species_primary_candidates_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
