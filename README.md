# AI Customer Complaint and Case Processing System

Batch workflow that reads customer documents from a local folder, extracts a structured case, writes a customer email, and writes an internal case summary.

This is Project 1 from the GenAI Development Program final evaluation: a document workflow with structured output, separate AI steps, and batch processing.

## Problem statement

Support staff receive complaint files in mixed formats. The same three tasks are repeated for every file: capture the case fields, reply to the customer, and brief a manager. Doing that by hand is slow, and a single model call that tries to do all three tasks is hard to validate.

## Solution overview

Each file goes through three separate model calls.

1. Structured extraction returns a Pydantic object. The raw model text is not saved as the case record.
2. A customer email is written from the source document and the extracted fields.
3. An internal case summary is written from the same inputs.

Extraction runs first. The email and the summary then run in parallel, because neither depends on the other. One bad file is logged and the batch continues.

```mermaid
flowchart TD
    A[data folder] --> B[Ingestion: txt, pdf, docx]
    B --> C[Step 1: structured extraction]
    C --> D[Step 2: customer email]
    C --> E[Step 3: internal case summary]
    D --> F[output folders and final_report.csv]
    E --> F
```

## Technology stack

- Python 3.10+
- OpenAI or Gemini, selected with `LLM_PROVIDER`
- Pydantic for the case schema
- pypdf and python-docx for file reading
- ThreadPoolExecutor for the email and summary pair
- Python logging to the console and `logs/workflow.log`

## Project structure

```text
complaint-workflow/
├── main.py
├── requirements.txt
├── .env.example
├── data/                          # sample complaints and error-case files
├── src/
│   ├── config.py                  # provider, model, folders
│   ├── ingestion.py               # txt, pdf, docx, file errors
│   ├── schemas.py                 # Pydantic case schema
│   ├── prompts.py                 # one prompt per AI task
│   ├── llm.py                     # API calls and JSON validation
│   ├── workflow.py                # sequential then parallel orchestration
│   └── report.py                  # final_report.csv
├── sample_output/                 # format examples, not a live model run
└── output/                        # created when you run the app
    ├── structured_data/
    ├── customer_emails/
    ├── case_summaries/
    └── final_report.csv
```

## Setup

From PowerShell:

```powershell
cd "D:\AI Tutorials\complaint-workflow"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and set the provider you can call.

Gemini:

```text
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_key_here
```

OpenAI:

```text
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=your_key_here
```

The key stays in `.env`. That file is listed in `.gitignore`.

## How to run

```powershell
python main.py
```

Optional paths:

```powershell
python main.py --data-dir data --output-dir output --provider gemini
```

Local checks that do not call a model:

```powershell
python -m unittest tests.test_local
```

Rebuild the PDF and DOCX samples if those files are missing:

```powershell
python scripts\build_sample_data.py
```

## Sample inputs

| File | What it shows |
|---|---|
| `data/complaint_001.txt` | Resolved billing complaint with contact details and an attached invoice |
| `data/complaint_002.pdf` | Product defect, photo attached, supervisor requested |
| `data/complaint_003.docx` | Late delivery, no phone number, partial resolution |
| `data/complaint_004.txt` | Thank-you note, not a complaint |
| `data/complaint_005.pdf` | Incomplete complaint with a missing name and email |
| `data/empty_note.txt` | Empty file |
| `data/diagram.png` | Unsupported type |
| `data/corrupt.pdf` | Unreadable PDF |

Excerpt from `complaint_001.txt`:

```text
Customer Name: Ananya Sharma
Email: ananya.sharma@example.com
Complaint:
I was charged twice for my March broadband bill. The invoice number is INV-2041.
Resolution provided:
The duplicate charge of Rs 999 was refunded on 14 March 2026.
```

## Sample outputs

`sample_output/` shows the file shapes for the billing complaint and a failed empty file. Those examples were written to document the format. A live run writes the model results to `output/` and replaces `output/final_report.csv`.

After a successful run you should see:

- `output/structured_data/complaint_001.json`
- `output/customer_emails/complaint_001.txt`
- `output/case_summaries/complaint_001.txt`
- `output/final_report.csv`

The CSV has one row per file, including files that failed ingestion.

## Key design decisions

- Three prompts and three calls. Extraction must succeed before the email and summary start, because both use the validated case.
- The case is accepted only after `ComplaintExtraction` validation. If validation fails, the same document is sent once more with the validation error.
- The email and summary prompts tell the model to use the source document and to leave out facts that are not there.
- Documents are processed one after another so logs stay readable. For each document, the email and summary run together in a pool of two workers.
- File errors are returned as failed rows. They are not raised out of the batch loop.

## Limitations

- Scanned PDFs and images are not read. Text is extracted directly from txt, pdf, and docx files.
- The model can still mislabel a category. The schema check rejects a broken shape, and it cannot prove every field is true.
- Results depend on the selected provider and model.
- No database or web interface. The entry point is `python main.py`.
