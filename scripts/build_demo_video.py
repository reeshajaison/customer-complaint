"""Render a demonstration video from the real project outputs."""

from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FRAMES = ROOT / "scripts" / "_demo_frames"
OUTPUT = ROOT / "Project-1-Demonstration.mp4"

W, H = 1280, 720
BG = (15, 23, 42)
CARD = (30, 41, 59)
TEAL = (45, 212, 191)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)
GREEN = (74, 222, 128)
RED = (248, 113, 113)
AMBER = (251, 191, 36)
LINE = (51, 65, 85)

FONT = "C:/Windows/Fonts/segoeui.ttf"
FONT_B = "C:/Windows/Fonts/segoeuib.ttf"
MONO = "C:/Windows/Fonts/consola.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap(draw: ImageDraw.ImageDraw, text: str, face: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if paragraph == "":
            lines.append("")
            continue
        words = paragraph.split(" ")
        current = ""
        for word in words:
            trial = word if not current else f"{current} {word}"
            if draw.textlength(trial, font=face) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def new_slide(kicker: str, index: int, total: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 8), fill=TEAL)
    draw.text((56, 28), kicker, font=font(FONT, 16), fill=TEAL)
    draw.text((W - 120, 28), f"{index} / {total}", font=font(FONT, 16), fill=MUTED)
    return image, draw


def card(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    draw.rounded_rectangle(box, radius=16, fill=CARD, outline=LINE, width=2)


def text_block(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    width: int,
    gap: int = 6,
) -> int:
    y = xy[1]
    for line in wrap(draw, text, face, width):
        draw.text((xy[0], y), line, font=face, fill=fill)
        y += face.size + gap
    return y


def save(image: Image.Image, name: str) -> None:
    FRAMES.mkdir(parents=True, exist_ok=True)
    image.save(FRAMES / name)


def slide_title() -> None:
    image, draw = new_slide("GENAI DEVELOPMENT PROGRAM  ·  PROJECT 1", 1, 11)
    draw.text((56, 180), "AI Customer Complaint", font=font(FONT_B, 54), fill=WHITE)
    draw.text((56, 250), "and Case Processing System", font=font(FONT_B, 54), fill=WHITE)
    draw.text((56, 360), "A batch workflow with three separate model calls.", font=font(FONT, 26), fill=MUTED)
    draw.rounded_rectangle((56, 450, 430, 510), radius=12, fill=TEAL)
    draw.text((78, 466), "python main.py", font=font(MONO, 26), fill=BG)
    draw.text((460, 466), "8 files   ·   5 completed   ·   3 recorded failures", font=font(FONT, 22), fill=WHITE)
    save(image, "01.png")


def slide_flow() -> None:
    image, draw = new_slide("HOW ONE FILE IS PROCESSED", 2, 11)
    draw.text((56, 78), "Extraction first. Email and summary together.", font=font(FONT_B, 34), fill=WHITE)
    steps = [
        ("1", "Read", "txt, pdf, docx\nfrom data/"),
        ("2", "Extract", "Validated case\nnot raw model text"),
        ("3", "Write", "Email and summary\nin parallel"),
        ("4", "Report", "JSON, text files,\nand one CSV row"),
    ]
    x = 56
    for number, title, body in steps:
        card(draw, (x, 180, x + 270, 470))
        draw.ellipse((x + 20, 206, x + 68, 254), fill=TEAL)
        draw.text((x + 33, 214), number, font=font(FONT_B, 22), fill=BG)
        draw.text((x + 84, 214), title, font=font(FONT_B, 26), fill=WHITE)
        text_block(draw, body, (x + 24, 290), font(FONT, 22), MUTED, 220, 8)
        if number != "4":
            draw.text((x + 278, 300), ">", font=font(FONT_B, 28), fill=TEAL)
        x += 300
    draw.text((56, 520), "A file that cannot be read is logged and the next file still runs.", font=font(FONT, 22), fill=MUTED)
    save(image, "02.png")


def slide_inputs() -> None:
    image, draw = new_slide("SAMPLE INPUTS IN data/", 3, 11)
    draw.text((56, 78), "Five complaints, plus three files that should fail.", font=font(FONT_B, 32), fill=WHITE)
    rows = [
        ("complaint_001.txt", "Resolved billing complaint", GREEN),
        ("complaint_002.pdf", "Product defect, supervisor requested", GREEN),
        ("complaint_003.docx", "Late delivery, partial resolution", GREEN),
        ("complaint_004.txt", "Thank-you note, not a complaint", AMBER),
        ("complaint_005.pdf", "Missing customer name and email", AMBER),
        ("corrupt.pdf", "Unreadable PDF", RED),
        ("diagram.png", "Unsupported file type", RED),
        ("empty_note.txt", "Empty file", RED),
    ]
    y = 150
    for name, detail, color in rows:
        draw.rounded_rectangle((56, y, 1224, y + 58), radius=10, fill=CARD)
        draw.rectangle((56, y, 64, y + 58), fill=color)
        draw.text((84, y + 14), name, font=font(MONO, 22), fill=WHITE)
        draw.text((470, y + 16), detail, font=font(FONT, 22), fill=MUTED)
        y += 66
    save(image, "03.png")


def terminal(title: str, lines: list[tuple[str, tuple[int, int, int]]], index: int, caption: str) -> None:
    image, draw = new_slide(title, index, 11)
    card(draw, (56, 80, 1224, 620))
    draw.rounded_rectangle((56, 80, 1224, 128), radius=16, fill=(15, 23, 42))
    draw.rectangle((56, 110, 1224, 128), fill=(15, 23, 42))
    draw.ellipse((78, 96, 94, 112), fill=RED)
    draw.ellipse((104, 96, 120, 112), fill=AMBER)
    draw.ellipse((130, 96, 146, 112), fill=GREEN)
    draw.text((170, 92), "PowerShell    python main.py", font=font(MONO, 16), fill=MUTED)
    y = 148
    face = font(MONO, 16)
    for line, color in lines:
        draw.text((80, y), line, font=face, fill=color)
        y += 26
    draw.text((56, 650), caption, font=font(FONT, 18), fill=MUTED)
    save(image, f"{index:02}.png")


def slide_log_success() -> None:
    info = WHITE
    ok = GREEN
    lines = [
        ("Starting batch provider=gemini model=gemini-3.5-flash-lite", info),
        ("Found 8 file(s) in data", info),
        ("Processing complaint_001.txt", info),
        ("Step 1/3 Structured extraction : complaint_001.txt", TEAL),
        ("Step 2/3 and 3/3 email and case summary in parallel", TEAL),
        ("Completed complaint_001.txt", ok),
        ("Processing complaint_002.pdf", info),
        ("Step 1/3 Structured extraction : complaint_002.pdf", TEAL),
        ("Step 2/3 and 3/3 email and case summary in parallel", TEAL),
        ("Completed complaint_002.pdf", ok),
        ("Processing complaint_003.docx", info),
        ("Step 1/3 Structured extraction : complaint_003.docx", TEAL),
        ("Step 2/3 and 3/3 email and case summary in parallel", TEAL),
        ("Completed complaint_003.docx", ok),
    ]
    terminal("REAL RUN LOG", lines, 4, "From logs/workflow.log. Documents run one after another.")


def slide_log_rest() -> None:
    info = WHITE
    lines = [
        ("Completed complaint_004.txt", GREEN),
        ("Completed complaint_005.pdf", GREEN),
        ("Processing corrupt.pdf", info),
        ("ERROR  Ingestion failed: Could not read file", RED),
        ("Processing diagram.png", info),
        ("ERROR  Unsupported file type: .png", RED),
        ("Processing empty_note.txt", info),
        ("ERROR  File has no readable text", RED),
        ("", info),
        ("Finished 8 file(s): 5 succeeded, 3 failed.", GREEN),
        ("Report: output/final_report.csv", TEAL),
    ]
    terminal("BAD FILES DO NOT STOP THE BATCH", lines, 5, "Each failure is one row. The batch still writes the report.")


def slide_json() -> None:
    image, draw = new_slide("STEP 1  ·  STRUCTURED CASE", 6, 11)
    draw.text((56, 72), "complaint_001.json is accepted only after Pydantic validation.", font=font(FONT_B, 26), fill=WHITE)
    card(draw, (56, 130, 1224, 640))
    body = """{
  "customer_name": "Ananya Sharma",
  "email": "ananya.sharma@example.com",
  "phone_number": "+91-9876543210",
  "complaint_category": "Billing",
  "issue_description": "Charged twice for the March broadband bill. Invoice INV-2041.",
  "resolution_provided": "The duplicate charge of Rs 999 was refunded on 14 March 2026.",
  "is_complaint": "Yes",
  "escalation_required": "No",
  "supporting_document_available": "Yes",
  "overall_case_status": "Resolved",
  "source_file": "complaint_001.txt"
}"""
    y = 152
    face = font(MONO, 20)
    for line in body.split("\n"):
        draw.text((80, y), line, font=face, fill=WHITE)
        y += 30
    draw.text((80, 590), "Saved to output/structured_data/. The raw model text is not the case record.", font=font(FONT, 18), fill=MUTED)
    save(image, "06.png")


def slide_email() -> None:
    image, draw = new_slide("STEP 2  ·  CUSTOMER EMAIL", 7, 11)
    draw.text((56, 72), "Uses the source document and the extracted case. No invented facts.", font=font(FONT_B, 26), fill=WHITE)
    card(draw, (56, 140, 1224, 620))
    body = (
        "Subject: Update regarding your billing inquiry for invoice INV-2041\n\n"
        "Dear Ananya Sharma,\n\n"
        "We are writing regarding your report of being charged twice for your March broadband plan bill, invoice INV-2041. Both charges of Rs 999 appeared on your card statement.\n\n"
        "The duplicate charge of Rs 999 was refunded on 14 March 2026, and you confirmed the refund on the same call. Your case is now closed.\n\n"
        "Customer Support"
    )
    text_block(draw, body, (84, 168), font(FONT, 22), WHITE, 1100, 8)
    draw.text((84, 560), "output/customer_emails/complaint_001.txt", font=font(MONO, 18), fill=TEAL)
    save(image, "07.png")


def slide_summary() -> None:
    image, draw = new_slide("STEP 3  ·  INTERNAL CASE SUMMARY", 8, 11)
    draw.text((56, 72), "Written for a support manager, with the five required headings.", font=font(FONT_B, 26), fill=WHITE)
    items = [
        ("Case overview", "Ananya Sharma was charged twice for invoice INV-2041. Both charges were Rs 999."),
        ("Key issue", "A duplicate charge of Rs 999 on the March broadband bill."),
        ("Action taken", "The duplicate charge was refunded on 14 March 2026 and confirmed on the same call."),
        ("Current status", "The case is closed after the refund."),
        ("Recommended next action", "Close the case after confirming the customer received the resolution."),
    ]
    y = 130
    for heading, detail in items:
        card(draw, (56, y, 1224, y + 96))
        draw.text((80, y + 12), heading, font=font(FONT_B, 20), fill=TEAL)
        draw.text((80, y + 46), detail, font=font(FONT, 20), fill=WHITE)
        y += 106
    save(image, "08.png")


def slide_not_complaint() -> None:
    image, draw = new_slide("A THANK-YOU NOTE IS NOT A COMPLAINT", 9, 11)
    draw.text((56, 78), "complaint_004.txt  ·  Priya Menon", font=font(FONT_B, 32), fill=WHITE)
    pairs = [
        ("is_complaint", "No"),
        ("complaint_category", "Not Applicable"),
        ("overall_case_status", "Not a Complaint"),
        ("resolution_provided", "null"),
    ]
    x = 56
    for label, value in pairs:
        card(draw, (x, 150, x + 290, 270))
        draw.text((x + 20, 172), label, font=font(FONT, 16), fill=MUTED)
        draw.text((x + 20, 208), value, font=font(FONT_B, 24), fill=WHITE)
        x += 306
    card(draw, (56, 300, 1224, 470))
    draw.text((80, 322), "Customer email", font=font(FONT_B, 18), fill=TEAL)
    text_block(
        draw,
        "Thank you for sharing your experience of the router installation. No complaint case is open.",
        (80, 360),
        font(FONT, 24),
        WHITE,
        1100,
        8,
    )
    card(draw, (56, 490, 1224, 640))
    draw.text((80, 512), "Recommended next action", font=font(FONT_B, 18), fill=TEAL)
    draw.text((80, 552), "Not a Complaint: no case action.", font=font(FONT, 24), fill=WHITE)
    save(image, "09.png")


def slide_report() -> None:
    image, draw = new_slide("output/final_report.csv", 10, 11)
    draw.text((56, 72), "One row for every file, including the files that failed.", font=font(FONT_B, 28), fill=WHITE)
    headers = ["File", "Status", "Category", "Case status", "Error"]
    rows = [
        ("complaint_001.txt", "success", "Billing", "Resolved", ""),
        ("complaint_002.pdf", "success", "Product Defect", "Escalated", ""),
        ("complaint_003.docx", "success", "Delivery", "In Progress", ""),
        ("complaint_004.txt", "success", "Not Applicable", "Not a Complaint", ""),
        ("complaint_005.pdf", "success", "Product Defect", "Open", ""),
        ("corrupt.pdf", "Failed", "", "", "Could not read file"),
        ("diagram.png", "Failed", "", "", "Unsupported type: .png"),
        ("empty_note.txt", "Failed", "", "", "No readable text"),
    ]
    widths = [280, 140, 220, 230, 290]
    x0, y = 56, 140
    draw.rounded_rectangle((x0, y, 1224, y + 44), radius=8, fill=TEAL)
    x = x0 + 16
    for header, width in zip(headers, widths):
        draw.text((x, y + 10), header, font=font(FONT_B, 18), fill=BG)
        x += width
    y += 50
    for name, status, category, case_status, error in rows:
        draw.rounded_rectangle((x0, y, 1224, y + 52), radius=8, fill=CARD)
        values = [name, status, category, case_status, error]
        x = x0 + 16
        for value, width in zip(values, widths):
            color = GREEN if value == "success" else RED if value == "Failed" or error and value == error else WHITE
            draw.text((x, y + 14), value, font=font(MONO, 16), fill=color)
            x += width
        y += 58
    save(image, "10.png")


def slide_close() -> None:
    image, draw = new_slide("WHAT THE RUN SHOWS", 11, 11)
    points = [
        ("Three model calls", "Extract the case, then write the email and the summary."),
        ("Structured output", "The case is a validated Pydantic object, then saved as JSON."),
        ("Parallel where it helps", "Email and summary run together. Documents stay in order."),
        ("Errors stay in the batch", "8 files processed. 5 succeeded. 3 failed and were reported."),
    ]
    y = 110
    for title, detail in points:
        card(draw, (56, y, 1224, y + 110))
        draw.text((84, y + 18), title, font=font(FONT_B, 26), fill=TEAL)
        draw.text((84, y + 58), detail, font=font(FONT, 22), fill=WHITE)
        y += 124
    save(image, "11.png")


def encode() -> None:
    slides = [
        ("01.png", 5),
        ("02.png", 7),
        ("03.png", 7),
        ("04.png", 8),
        ("05.png", 8),
        ("06.png", 8),
        ("07.png", 8),
        ("08.png", 8),
        ("09.png", 7),
        ("10.png", 9),
        ("11.png", 6),
    ]
    listing = FRAMES / "list.txt"
    lines = []
    for name, duration in slides:
        lines.append(f"file '{(FRAMES / name).as_posix()}'")
        lines.append(f"duration {duration}")
    lines.append(f"file '{(FRAMES / slides[-1][0]).as_posix()}'")
    listing.write_text("\n".join(lines), encoding="utf-8")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(listing),
            "-vf",
            "fps=30,format=yuv420p",
            "-c:v",
            "libx264",
            "-movflags",
            "+faststart",
            str(OUTPUT),
        ],
        check=True,
    )


def main() -> None:
    slide_title()
    slide_flow()
    slide_inputs()
    slide_log_success()
    slide_log_rest()
    slide_json()
    slide_email()
    slide_summary()
    slide_not_complaint()
    slide_report()
    slide_close()
    encode()
    print(OUTPUT)


if __name__ == "__main__":
    main()
