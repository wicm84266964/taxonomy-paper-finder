# Taxonomy PDF Harvest

[中文说明](README.zh-CN.md)

Agent-neutral skill package for collecting legally accessible scholarly PDFs and metadata for taxonomy, biodiversity, new-species, animal-taxonomy, and plant-taxonomy literature.

This repository is designed for any agent or human operator that can read local files, run Python, and manage output folders. It is not tied to a specific agent platform.

## What It Does

- Searches open scholarly metadata sources: OpenAlex, Crossref, and Europe PMC.
- Deduplicates records by DOI or normalized title.
- Writes reusable metadata outputs: `records.csv`, `doi_list.txt`, and `summary.json`.
- Downloads PDFs only from candidate URLs exposed by open metadata records, public landing pages, or optional Unpaywall lookups.
- Validates PDF headers before saving files.
- Supports resumable download runs through `download_manifest.csv`.

## What It Does Not Do

- It does not use Sci-Hub, LibGen, paywall bypasses, CAPTCHA bypasses, or logged-in scraping.
- It does not guarantee that every open-access PDF may be redistributed. Check each article's license before sharing downloaded PDFs.
- It does not include harvested PDFs or generated run outputs in the repository.

## Repository Layout

```text
taxonomy-pdf-harvest/
├── AGENT.md
├── SKILL.md
├── scripts/
│   └── oa_pdf_harvester.py
└── references/
    └── query_patterns.md
```

## Quick Start

Search first:

```powershell
python ".\scripts\oa_pdf_harvester.py" `
  --query "Tephritidae sp. nov." `
  --query "Tephritidae new species" `
  --query "Tephritidae taxonomic revision" `
  --output ".\runs\tephritidae_search" `
  --max-results 2000 `
  --search-only
```

Then download from the saved `records.csv`:

```powershell
python ".\scripts\oa_pdf_harvester.py" `
  --records-input ".\runs\tephritidae_search\records.csv" `
  --output ".\runs\tephritidae_pdf_2020_2026" `
  --year-from 2020 `
  --year-to 2026 `
  --sort recent `
  --candidate-only `
  --resume `
  --timeout 10 `
  --delay 0.1
```

Read [AGENT.md](AGENT.md) for the full workflow and [references/query_patterns.md](references/query_patterns.md) for query expansion patterns.

## Optional Unpaywall Lookup

Unpaywall requires an email address. Use it when records have DOI values but sparse PDF URLs:

```powershell
python ".\scripts\oa_pdf_harvester.py" `
  --records-input ".\runs\tephritidae_search\records.csv" `
  --output ".\runs\tephritidae_unpaywall_fill" `
  --email "name@example.com" `
  --use-unpaywall `
  --unpaywall-missing-only `
  --candidate-only `
  --resume
```

## Legal And Ethical Use

Use this package only for lawful access to open scholarly material. Respect publisher terms, API terms, robots policies where applicable, and article-level licenses.

Do not commit downloaded PDFs, private credentials, local agent state, or generated harvest outputs to the repository.

## License

MIT License. See [LICENSE](LICENSE).
