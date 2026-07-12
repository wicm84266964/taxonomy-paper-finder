from __future__ import annotations

import json
import copy
import tempfile
import unittest
from pathlib import Path

from test_support import ROOT, load_fixture, load_script


bridge = load_script("bridge_to_harvest", "bridge_to_harvest.py")
export_digest = load_script("export_digest", "export_digest.py")
fetch_candidates = load_script("fetch_candidates", "fetch_candidates.py")
harvester = load_script("oa_pdf_harvester", "oa_pdf_harvester.py")
validate_report = load_script("validate_report", "validate_report.py")


class UnifiedWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.report = load_fixture("screening-report-sample.json")

    def test_skill_uses_new_public_name(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: taxonomy-paper-finder", skill)
        self.assertIn("Taxonomy Paper Finder", skill)

    def test_normalized_candidate_contains_harvest_fields(self) -> None:
        record = fetch_candidates.normalize_record(
            "biorxiv",
            "10.1101/2026.07.12.123456",
            "A biodiversity benchmark",
            "Abstract",
            ["A. Researcher"],
            "2026-07-12",
            "https://example.org/paper",
            ["biodiversity foundation model"],
            pdf_url="https://example.org/paper.pdf",
            doi_url="https://doi.org/10.1101/2026.07.12.123456",
            journal="bioRxiv",
        )
        self.assertEqual(record["doi"], "10.1101/2026.07.12.123456")
        self.assertEqual(record["year"], "2026")
        self.assertEqual(record["pdf_urls"], ["https://example.org/paper.pdf"])

    def test_valid_report_passes_contract(self) -> None:
        self.assertEqual(validate_report.validate_report(self.report), [])

    def test_bridge_defaults_to_deep_reads(self) -> None:
        rows = bridge.bridge_report(self.report)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["doi"], "10.1101/2026.07.12.123456")
        self.assertIn(".full.pdf", rows[0]["pdf_urls"])

    def test_bridge_supports_primary_selection(self) -> None:
        rows = bridge.bridge_report(self.report, "primary")
        self.assertEqual([row["source"] for row in rows], ["biorxiv"])

    def test_bridge_rejects_missing_selected_candidate(self) -> None:
        report = copy.deepcopy(self.report)
        report["recommendations"]["deep_reads"][0]["candidate_id"] = "missing:paper"
        with self.assertRaisesRegex(ValueError, "missing from inspected_candidates"):
            bridge.bridge_report(report)

    def test_bridge_output_is_readable_by_harvester(self) -> None:
        rows = bridge.bridge_report(self.report, "shortlist")
        with tempfile.TemporaryDirectory() as tmp_dir:
            outputs = bridge.write_harvest_inputs(Path(tmp_dir), rows)
            records = harvester.read_records_csv(outputs["records"])
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0].doi, "10.1101/2026.07.12.123456")
            self.assertEqual(records[0].authors, "A. Researcher; B. Taxonomist")
            self.assertEqual(len(records[0].pdf_urls), 1)

    def test_export_report_writes_digest_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            config_dir = root / "config"
            config_dir.mkdir(parents=True)
            runtime_config = config_dir / "runtime.json"
            runtime_config.write_text(
                json.dumps(
                    {
                        "runtime_root": "../runtime",
                        "candidates_dir": "candidates",
                        "reports_dir": "reports",
                        "digests_dir": "digests",
                        "papers_dir": "papers",
                    }
                ),
                encoding="utf-8",
            )
            report_path = root / "report.json"
            report_path.write_text(json.dumps(self.report), encoding="utf-8")
            outputs = export_digest.export_report(report_path, runtime_config)
            self.assertTrue(outputs["json"].exists())
            self.assertTrue(outputs["markdown"].exists())
            self.assertTrue(outputs["html"].exists())

    def test_fetch_candidates_uses_offline_fallback_when_sources_are_disabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            config_dir = root / "config"
            config_dir.mkdir(parents=True)
            fetch_config = config_dir / "fetch.json"
            runtime_config = config_dir / "runtime.json"
            fetch_config.write_text(
                json.dumps(
                    {
                        "limits": {
                            "max_per_source": 2,
                            "request_timeout_seconds": 1,
                            "retries": 0,
                            "retry_pause_seconds": 0,
                            "between_source_pause_seconds": 0,
                        },
                        "watch_groups": [],
                        "sources": {
                            "arxiv": {"enabled": False},
                            "biorxiv": {"enabled": False},
                            "pubmed": {"enabled": False},
                        },
                    }
                ),
                encoding="utf-8",
            )
            runtime_config.write_text(
                json.dumps(
                    {
                        "runtime_root": "../runtime",
                        "candidates_dir": "candidates",
                        "reports_dir": "reports",
                        "digests_dir": "digests",
                        "papers_dir": "papers",
                    }
                ),
                encoding="utf-8",
            )
            output = fetch_candidates.fetch_all_candidates(fetch_config, runtime_config)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(payload["used_fallback"])
            self.assertEqual(payload["source"], "taxonomy-paper-finder")

    def test_harvester_deduplicates_records_by_doi(self) -> None:
        first = harvester.Record(source="crossref", doi="10.1234/example", title="First title")
        second = harvester.Record(source="openalex", doi="https://doi.org/10.1234/example", title="Richer title")
        merged = harvester.merge_records([first, second])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0].doi, "10.1234/example")


if __name__ == "__main__":
    unittest.main()
