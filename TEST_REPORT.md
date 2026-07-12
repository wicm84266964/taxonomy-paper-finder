# Taxonomy Paper Finder Test Report

## Unified workflow regression (2026-07-12)

- 10 offline unit tests pass.
- Coverage includes normalized daily candidates, report validation, digest export,
  deep-read and primary selection, missing-candidate rejection, Harvest CSV
  compatibility, DOI normalization and deduplication, and offline fallback.
- Python compile checks pass for all scripts and tests.
- JSON parsing passes for configuration, schemas, and the screening-report fixture.
- A real CLI dry run converts one deep-read paper into `records.csv`, then the
  harvester reads it and records a `dry_run` manifest row without downloading.
- No PDF, database, model, runtime, or credential files are included in the repository.

## Historical harvest validation

Note: bulky `test_runs/` PDF outputs were removed after validation so this package stays portable. The counts below are retained as validation evidence.

## html_follow_smoke_test

- records.csv rows: 177
- DOI count: 165
- PDF count: 2
- PDF size: 2.08 MB
- Bad PDF headers: 0
- summary.json:
```json
{
  "records": 177,
  "downloaded": 2,
  "skipped": 0,
  "failed_or_no_url": 5,
  "output": "test_runs/html_follow_smoke_test"
}
```

## polished_recent_records_test

- records.csv rows: 2547
- DOI count: 2457
- PDF count: 5
- PDF size: 28.15 MB
- Bad PDF headers: 0
- summary.json:
```json
{
  "records": 2547,
  "downloaded": 5,
  "skipped": 0,
  "failed_or_no_url": 7,
  "output": "test_runs/polished_recent_records_test"
}
```

## polished_records_input_test

- records.csv rows: 6688
- DOI count: 6082
- PDF count: 3
- PDF size: 2.32 MB
- Bad PDF headers: 0
- summary.json:
```json
{
  "records": 6688,
  "downloaded": 3,
  "skipped": 0,
  "failed_or_no_url": 22,
  "output": "test_runs/polished_records_input_test"
}
```

## tephritidae_100pdf_download

- records.csv rows: 3136
- DOI count: 2980
- PDF count: 24
- PDF size: 36.5 MB
- Bad PDF headers: 0

## tephritidae_2020_2026_100pdf_download

- records.csv rows: 1203
- DOI count: 1192
- PDF count: 67
- PDF size: 486.21 MB
- Bad PDF headers: 0

## tephritidae_2020_2026_100pdf_fast

- records.csv rows: 1133
- DOI count: 1124
- PDF count: 21
- PDF size: 154.87 MB
- Bad PDF headers: 0

## tephritidae_full_search

- records.csv rows: 6688
- DOI count: 6082
- PDF count: 0
- PDF size: 0.0 MB
- Bad PDF headers: 0
- summary.json:
```json
{
  "records": 6688,
  "doi_count": 6082,
  "records_with_candidate_pdf_url": 5209,
  "output": "test_runs/tephritidae_full_search",
  "mode": "search_only"
}
```

## tephritidae_full_search_dryrun

- records.csv rows: 6828
- DOI count: 6254
- PDF count: 0
- PDF size: 0.0 MB
- Bad PDF headers: 0
