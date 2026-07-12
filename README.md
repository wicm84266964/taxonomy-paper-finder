# Taxonomy Paper Finder

[中文说明](README.zh-CN.md)

One agent-neutral Skill for taxonomy literature discovery, AI-assisted review,
daily recommendations, and legal open-access PDF acquisition.

## What It Does

- Monitors recent papers from arXiv, bioRxiv, and PubMed.
- Searches broad taxonomy metadata through OpenAlex, Crossref, and Europe PMC.
- Supports evidence-based shortlist, watchlist, reject, and deep-read decisions.
- Exports screening reports and JSON, Markdown, and HTML digests.
- Converts selected papers into resumable PDF harvest inputs.
- Downloads only legally exposed PDF URLs and validates PDF headers.
- Deduplicates by DOI or normalized title and records download status incrementally.

## Two Main Workflows

### Daily recommendations

```powershell
python scripts\fetch_candidates.py
python scripts\validate_report.py --report "<screening-report.json>"
python scripts\export_digest.py --report "<screening-report.json>"
```

After review and approval, bridge only selected papers to the downloader:

```powershell
python scripts\bridge_to_harvest.py `
  --report "<screening-report.json>" `
  --output "runs\selected" `
  --selection deep-reads
python scripts\oa_pdf_harvester.py `
  --records-input "runs\selected\records.csv" `
  --output "runs\selected" `
  --candidate-only --resume
```

### Topic or historical batch search

```powershell
python scripts\oa_pdf_harvester.py `
  --query "Tephritidae sp. nov." `
  --query "Tephritidae taxonomic revision" `
  --output "runs\tephritidae" `
  --max-results 2000 `
  --search-only
```

## Repository Layout

```text
taxonomy-paper-finder/
├── SKILL.md
├── AGENT.md
├── scripts/
│   ├── fetch_candidates.py
│   ├── validate_report.py
│   ├── export_digest.py
│   ├── bridge_to_harvest.py
│   └── oa_pdf_harvester.py
├── references/
├── assets/
├── config/
└── tests/
```

## Safety

This project uses open metadata and legally exposed PDF links only. It does not
use Sci-Hub, LibGen, paywall bypasses, CAPTCHA bypasses, or logged-in scraping.
Downloaded PDFs and run outputs are not part of the repository.

## License

MIT License. See [LICENSE](LICENSE).
