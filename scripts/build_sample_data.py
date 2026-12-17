"""Create the PDF and DOCX sample complaints, plus files used to show error handling."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

COMPLAINT_002 = """
Customer Complaint Record

Customer name: Rohan Iyer
Email: rohan.iyer@example.com
Phone: +91-9123456780
Product: NovaBrew Coffee Maker, model NB-200

Issue:
The machine leaks from the base after brewing. This started on the second use. A photo of the leak is attached.

Resolution provided:
None. The first agent refused a replacement. The customer asked to speak with a supervisor.

Escalation: Yes. A supervisor review is still required.
Supporting document: A photo of the leak is attached.
Current status: Open, waiting for supervisor review.
""".strip()

COMPLAINT_005 = """
Customer note received by phone

Name: not given
Email: not given
Phone: 9000012345
Product: washing machine

The caller said the washing machine makes a loud noise during the spin cycle.
No repair has been done.
The caller said a photo was sent, but no photo was received.
Please help.
No supervisor was requested.
""".strip()

COMPLAINT_003_ROWS = [
    ("Customer Name", "Meera Nair"),
    ("Email", "meera.nair@example.com"),
    ("Phone", "Not provided"),
    ("Order", "ORD-7781, wireless headphones"),
]

COMPLAINT_003_BODY = """
Issue:
The delivery was promised on 2 April 2026 and arrived on 9 April 2026. The box was damaged. The headphones still work.

Resolution:
The delivery fee was waived. The customer accepted this partial resolution. A replacement of the headphones was not requested.

Escalation: No
Supporting documents: None were provided.
Status: In progress until the delivery-fee waiver is confirmed on the order.
""".strip()


def write_pdf(path: Path, text: str) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 8, text)
    pdf.output(str(path))


def write_docx(path: Path) -> None:
    document = Document()
    document.add_heading("Customer Complaint Record", level=1)
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Field"
    table.rows[0].cells[1].text = "Value"
    for field, value in COMPLAINT_003_ROWS:
        row = table.add_row().cells
        row[0].text = field
        row[1].text = value
    for paragraph in COMPLAINT_003_BODY.split("\n"):
        document.add_paragraph(paragraph)
    document.save(str(path))


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    write_pdf(DATA / "complaint_002.pdf", COMPLAINT_002)
    write_pdf(DATA / "complaint_005.pdf", COMPLAINT_005)
    write_docx(DATA / "complaint_003.docx")
    (DATA / "diagram.png").write_bytes(b"\x89PNG\r\nnot-a-real-image")
    (DATA / "corrupt.pdf").write_text("this is not a pdf", encoding="utf-8")
    print(f"Sample files written to {DATA}")


if __name__ == "__main__":
    main()
