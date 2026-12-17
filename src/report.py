"""Write the consolidated CSV report for one batch"""

from __future__ import annotations
import csv
from dataclasses import dataclass
from pathlib import Path


REPORT_COLUMNS={
    "file_name",
    "status",
    "error_message",
    "customer_name",
    "email",
    "phone_number",
    "complaint_category",
    "issue_description",
    "resolution_provided",
    "is_complaint",
    "escalation_required",
    "supporting_document_available",
    "overall_case_status",
    "structured_output",
    "customer_email",
    "case_summary",
}

@dataclass
class FileResult:
    file_name: str
    status: str
    error_message: str = ""
    customer_name: str = ""
    email: str = ""
    phone_number: str = ""
    complaint_category: str = ""
    issue_description: str = ""
    resolution_provided: str = ""
    is_complaint: str = ""
    escalation_required: str = ""
    supporting_document_available: str = ""
    overall_case_status: str = ""
    structured_output: str = ""
    customer_email: str = ""
    case_summary: str = ""

def write_report(results: list[FileResult], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "final_report.csv"
    with report_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        for result in results:
            writer.writerow({column: getattr(result, column) for column in REPORT_COLUMNS})
    return report_path
