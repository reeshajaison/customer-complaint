"""Separate prompts for extraction , the customer email, and the case summary"""

from __future__ import annotations
import json
try:
    from src.schemas import ComplaintExtraction
except ModuleNotFoundError:
    from schemas import ComplaintExtraction

MAX_DOCUMENT_CHARS=12000

EXTRACTION_SYSTEM="""
You extract structured case fields from one customer document for a support operations team.
Use only facts written in the document. If a name, email, phone, or resolution is missing, return null.
Do not guess, complete, or invent contact details, amounts, dates, ticket numbers, or resolutions.
is_complaint is Yes only when the document describes a problem, a request for help with a problem, or dissatisfaction.
is_complaint is No for thanks, general feedback, or any note that says it is not a complaint.
escalation_required is Yes only when the document says the case was escalated, a supervisor was requested, or escalation is still required.
supporting_document_available is Yes only when the document says an attachment, photo, invoice, receipt, or screenshot is actually available.
overall_case_status must be one of: Open, In Progress, Resolved, Escalated, Not a Complaint.
Use Resolved when the document says the issue was already fixed and the case is closed.
Use Escalated when escalation is still required.
Use In Progress when some action started and the case is not closed.
Use Open when no resolution is recorded.
Use Not a Complaint when is_complaint is No.
complaint_category is a short label such as Billing, Delivery, Product Defect, Service, or Other.
Use Not Applicable as the category when the document is not a complaint.
issue_description is one or two sentences taken from the document.
Return a JSON object with exactly these keys:
customer_name, email, phone_number, complaint_category, issue_description, resolution_provided,
is_complaint, escalation_required, supporting_document_available, overall_case_status.

""".strip()


EMAIL_SYSTEM = """
You write a professional customer support email in plain text.
Use only facts from the source document and the extracted fields. Do not invent ticket numbers, agent names, refunds, replacements, dates, or compensation.
Start with a Subject line.
Address the customer by name when customer_name is present. Otherwise start the greeting with Hello.
Summarize the issue and state the resolution or the current status.
When resolution_provided is null, say the case is still under review and do not promise an outcome.
When is_complaint is No, thank the customer and state that no complaint case is open.
Sign off as Customer Support.
""".strip()

SUMMARY_SYSTEM = """
You write a concise internal case summary for a support manager.
Use only facts from the source document and the extracted fields. Do not invent actions or outcomes.
Use exactly these headings, each followed by one or two sentences:
Case overview
Key issue
Action taken
Current status
Recommended next action
If a fact is missing, write: Not provided in the source document.
Choose the recommended next action from the status:
Resolved: close the case after confirming the customer received the resolution.
Escalated: route the case to a supervisor with the extracted issue.
In Progress: complete the action already recorded. Do not add a new remedy.
Open: review the case and contact the customer with the available contact details.
Not a Complaint: no case action.
""".strip()


def clip_document(text:str)->str:
    if len(text)<=MAX_DOCUMENT_CHARS :
        return text
    return text[:MAX_DOCUMENT_CHARS]+"\n\n[Document truncated for processing]"

def extraction_messages(document_text:str)->tuple[str,str]:
    user=f"doument text :\n\"\"\"\n{clip_document(document_text)}\n\"\"\""
    return EXTRACTION_SYSTEM,user

def _case_user(document_text:str,case:ComplaintExtraction)->str:
    return (
        "Extracted Fields: \n"
        f"{_case_json(case)}\n\n"
        "Souce Document :\n"
        f"\"\"\"\n{clip_document(document_text)}\n\"\"\""
    )

def email_messages(document_text:str,case:ComplaintExtraction)->tuple[str,str]:
    return EMAIL_SYSTEM,_case_user(document_text,case)

def summary_messages(document_text:str,case:ComplaintExtraction)->tuple[str,str]:
    return SUMMARY_SYSTEM,_case_user(document_text,case)

def _case_json(case:ComplaintExtraction)->str:
    return json.dumps(case.model_dump(mode="json"),indent=2)
    

