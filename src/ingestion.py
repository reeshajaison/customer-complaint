"""Read Complaint files from local folder. """

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from docx import Document
from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.CRITICAL)

SUPPORTED_EXTENIONS={".txt",".pdf",".docx"}

@dataclass(frozen=True)
class LoadedDocument:
    path:Path
    text:str|None
    error:str|None


def list_input_files(data_dir:Path)->list[Path]:
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Data folder not found :{data_dir}.")
    files=[path for path in data_dir.iterdir() if path.is_file() and not path.name.startswith(".")]
    return sorted(files,key=lambda path:path.name.lower())

def load_document(path:Path)->LoadedDocument:
    extension=path.suffix.lower()
    if extension not in SUPPORTED_EXTENIONS:
        kind=extension or "no extension"
        return LoadedDocument(path,None,f"Unsupported file type: {kind}")

    try:
        if extension==".txt":
            text=path.read_text(encoding="utf-8")
        elif extension==".pdf":
            text=_read_pdf(path)
        else:
            text=_read_docx(path)    
    except Exception as exc:
        return LoadedDocument(path,None,f"Could not read file: {exc}")
                        

    if text is None or not text.strip():
        return LoadedDocument(path,None,"File has no readable text")
    return LoadedDocument(path,text.strip(),None)

def _read_pdf(path:Path)->str:
    reader=PdfReader(str(path))
    if reader.is_encrypted:
        raise ValueError("PDF is encrypted")
    pages=[(page.extract_text() or "").strip() for page in reader.pages]
    return "\n\n".join(page for  page in pages if page)




def _read_docx(path:Path)->str:
    document=Document(str(path))
    parts=[paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts)

