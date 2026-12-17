"""Local checks that do not call an LLM."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.ingestion import list_input_files, load_document
from src.llm import extract_json
from src.report import REPORT_COLUMNS, FileResult, write_report
from src.schemas import CaseStatus, ComplaintExtraction, YesNo

ROOT = Path(__file__).resolve().parents[1]


class IngestionTests(unittest.TestCase):
    def test_text_complaint_is_read(self) -> None:
        loaded = load_document(ROOT / "data" / "complaint_001.txt")
        self.assertIsNone(loaded.error)
        self.assertIn("Ananya Sharma", loaded.text or "")

    def test_docx_includes_table_cells(self) -> None:
        loaded = load_document(ROOT / "data" / "complaint_003.docx")
        self.assertIsNone(loaded.error)
        self.assertIn("Meera Nair", loaded.text or "")
        self.assertIn("ORD-7781", loaded.text or "")

    def test_pdf_text_is_read(self) -> None:
        loaded = load_document(ROOT / "data" / "complaint_002.pdf")
        self.assertIsNone(loaded.error)
        self.assertIn("Rohan Iyer", loaded.text or "")

    def test_empty_pdf_and_unsupported_files_fail_without_stopping_the_listing(self) -> None:
        files = [path.name for path in list_input_files(ROOT / "data")]
        self.assertIn("empty_note.txt", files)
        self.assertIn("diagram.png", files)
        self.assertIn("corrupt.pdf", files)

        empty = load_document(ROOT / "data" / "empty_note.txt")
        unsupported = load_document(ROOT / "data" / "diagram.png")
        corrupt = load_document(ROOT / "data" / "corrupt.pdf")
        self.assertEqual(empty.error, "File has no readable text")
        self.assertEqual(unsupported.error, "Unsupported file type: .png")
        self.assertIsNotNone(corrupt.error)
        self.assertTrue((corrupt.error or "").startswith("Could not read file:"))


class SchemaTests(unittest.TestCase):
    def test_yes_no_and_status_are_normalized(self) -> None:
        case = ComplaintExtraction.model_validate(
            {
                "customer_name": "Ananya Sharma",
                "email": "n/a",
                "phone_number": "",
                "complaint_category": "Billing",
                "issue_description": "Duplicate broadband charge.",
                "resolution_provided": "Refund completed.",
                "is_complaint": "yes",
                "escalation_required": "false",
                "supporting_document_available": "Yes",
                "overall_case_status": "closed",
            }
        )
        self.assertIsNone(case.email)
        self.assertIsNone(case.phone_number)
        self.assertEqual(case.is_complaint, YesNo.YES)
        self.assertEqual(case.escalation_required, YesNo.NO)
        self.assertEqual(case.overall_case_status, CaseStatus.RESOLVED)

    def test_json_fence_is_parsed(self) -> None:
        payload = extract_json('```json\n{"customer_name": "A"}\n```')
        self.assertEqual(payload["customer_name"], "A")


class ReportTests(unittest.TestCase):
    def test_report_contains_the_expected_columns(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = write_report(
                [FileResult(file_name="empty_note.txt", status="failed", error_message="File has no readable text")],
                Path(folder),
            )
            header = path.read_text(encoding="utf-8").splitlines()[0]
            self.assertEqual(header.split(","), REPORT_COLUMNS)


class SampleFormatTests(unittest.TestCase):
    def test_illustrative_sample_matches_the_schema(self) -> None:
        raw = json.loads((ROOT / "sample_output" / "structured_data" / "complaint_001.json").read_text(encoding="utf-8"))
        raw.pop("source_file")
        ComplaintExtraction.model_validate(raw)


if __name__ == "__main__":
    unittest.main()
