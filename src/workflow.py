"""Orchestrate ingestion,structrued extraction,email and case summary"""

from __future__ import annotations

import json
import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    from src.config import ROOT
    from src.ingestion import LoadedDocument, list_input_files, load_document
    from src.llm import LLMClient
    from src.report import FileResult
    from src.schemas import ComplaintExtraction
except ModuleNotFoundError:
    from config import ROOT
    from ingestion import LoadedDocument, list_input_files, load_document
    from llm import LLMClient
    from report import FileResult
    from schemas import ComplaintExtraction

logger = logging.getLogger("complaint_workflow.workflow")

def output_folder(output_dir:Path)->dict[str,Path]:
    folders={
        "structured":output_dir/"structured_data",
        "emails":output_dir/"customer_emails",
        "summaries":output_dir/"case_summaries"
    }
    for folder in folders.values():
        folder.mkdir(parents=True,exist_ok=True)
    return folders

def process_batch(client:LLMClient,data_dir:Path,output_dir:Path)->list[FileResult]:
    folders=output_folder(output_dir)
    files=list_input_files(data_dir)
    logger.info("Found %s file(s) in %s",len(files),data_dir)
    results: list[FileResult] = []
    for path in files:
        logger.info("Processing %s",path.name)
        loaded=load_document(path)
        results.append(process_document(client,loaded,folders))
    return results

def process_document(
    client:LLMClient,
    loaded:LoadedDocument,
    folders:dict[str,Path]
)->FileResult:
#Run 3 tasks for one file.
    file_name=loaded.path.name
    if loaded.error or loaded.text is None:
        message=loaded.error or "File has no reable text"
        logger.error("Ingestion failed for %s:%s ",file_name,message)
        return FileResult(file_name=file_name,status="Failed",error_message=message)
    
    logger.info("Step 1/3 Structured extraction :%s",file_name)
    try:
        case=client.extract_case(loaded.text)
    except Exception as exc:
        logger.error("Extraction failed for %s:%s",file_name,exc)
        return FileResult(file_name=file_name,status="Failed",error_message=f"Extraction failed : {exc}")

    structured_path=_write_json(folders["structured"] / f"{loaded.path.stem}.json",file_name,case)
    logger.info("Step 2/3 and 3/3 running customer email and case summary in parallel:%s",file_name)
    email,email_error,summary,summary_error=_email_and_summary(client,loaded.text,case)

    email_path=""
    summary_path=""

    if email:
        destination=folders["emails"]/f"{loaded.path.stem}.txt"
        destination.write_text(email+"\n",encoding="utf-8")
        email_path=_display_path(destination)
    if summary:
        destination = folders["summaries"] / f"{loaded.path.stem}.txt"
        destination.write_text(summary + "\n", encoding="utf-8")
        summary_path = _display_path(destination)

    errors = [message for message in (email_error, summary_error) if message]
    result = _result_from_case(file_name, case, structured_path, email_path, summary_path)
    if errors:
        result.status = "failed"
        result.error_message = "; ".join(errors)
        logger.error("Generation failed for %s: %s", file_name, result.error_message)
    else:
        result.status = "success"
        logger.info("Completed %s", file_name)
    return result

def _email_and_summary(
    client: LLMClient,
    document_text: str,
    case: ComplaintExtraction,
) -> tuple[str, str, str, str]:
    with ThreadPoolExecutor(max_workers=2) as executor:
        email_future = executor.submit(client.write_email, document_text, case)
        summary_future = executor.submit(client.write_summary, document_text, case)
        email, email_error = _future_text(email_future, "Customer email")
        summary, summary_error = _future_text(summary_future, "Case summary")
    return email, email_error, summary, summary_error

def _future_text(future, label: str) -> tuple[str, str]:
    try:
        text = future.result().strip()
    except Exception as exc:
        return "", f"{label} failed: {exc}"
    if not text:
        return "", f"{label} failed: the model returned an empty response."
    return text, ""


def _write_json(path: Path, file_name: str, case: ComplaintExtraction) -> str:
    payload = case.model_dump(mode="json")
    payload["source_file"] = file_name
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return _display_path(path)


def _result_from_case(
    file_name: str,
    case: ComplaintExtraction,
    structured_path: str,
    email_path: str,
    summary_path: str,
) -> FileResult:
    data = case.model_dump(mode="json")
    return FileResult(
        file_name=file_name,
        status="success",
        customer_name=data.get("customer_name") or "",
        email=data.get("email") or "",
        phone_number=data.get("phone_number") or "",
        complaint_category=data.get("complaint_category") or "",
        issue_description=_one_line(data.get("issue_description") or ""),
        resolution_provided=_one_line(data.get("resolution_provided") or ""),
        is_complaint=data.get("is_complaint") or "",
        escalation_required=data.get("escalation_required") or "",
        supporting_document_available=data.get("supporting_document_available") or "",
        overall_case_status=data.get("overall_case_status") or "",
        structured_output=structured_path,
        customer_email=email_path,
        case_summary=summary_path,
    )


def _one_line(value: str) -> str:
    return " ".join(value.split())


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)





                          

