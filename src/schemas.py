"""Pydantic schema for structured complaint extraction"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel,Field,field_validator

_MISSING={"","null",'none',"n/a","na","not provided","unknown","nil"}

class YesNo(str,Enum):
    YES="Yes"
    NO="No"


class CaseStatus(str,Enum):
    OPEN="Open"
    IN_PROGRESS="In Progress"
    RESOLVED="Resolved"
    ESCALATED="Escalated"
    NOT_A_COMPLAINT="Not a Complaint"

def _clean_optional(value:object)->Optional[str]:
    if value==None:
        return None
    text=str(value).strip()
    if(text.lower() in _MISSING):
        return None
    return text

class ComplaintExtraction(BaseModel):
    #Fields extracted from one customer document.Null means the document did not say.

    customer_name:Optional[str]=None
    email:Optional[str]=None
    phone_number:Optional[str]=None
    complaint_category:str=Field(description="Short label such as Billing,Delivery,Product Defect,Service or Other")
    issue_description:str
    resolution_provided:Optional[str]=None
    is_complaint:YesNo
    escalation_required:YesNo
    supporting_document_available:YesNo
    overall_case_status:CaseStatus

    @field_validator("customer_name","email","phone_number","resolution_provided",mode="before")
    @classmethod
    def blank_to_none(cls,value:object)->Optional[str]:
        return _clean_optional(value)

    @field_validator("complaint_category","issue_description",mode="before")
    @classmethod
    def required_text(cls,value:object)->str:
        text=_clean_optional(value)
        if text is None:
            raise ValueError("A Value from the document is required.")
        return text

    @field_validator("is_complaint","escalation_required","supporting_document_available",mode="before")
    @classmethod
    def normalize_yes_no(cls,value:object)->object:
        if isinstance(value,YesNo):
            return value
        text=str(value).strip().lower()
        if text in {"yes","y","true"}:
            return YesNo.YES.value
        if text in ("no","n","false"):
            return YesNo.NO.value
        return value

    @field_validator("overall_case_status",mode="before")
    @classmethod
    def normalize_status(cls,value:object)->object:
        if isinstance(value,CaseStatus):
            return value
        text=" ".join(str(value).strip().lower().replace("-"," ").replace("_"," ").split())
        mapped={
            "open":CaseStatus.OPEN.value,
            "new":CaseStatus.OPEN.value,
            "pending":CaseStatus.IN_PROGRESS.value,
            "in progress":CaseStatus.IN_PROGRESS.value,
            "inprogress":CaseStatus.IN_PROGRESS.value,
            "partial":CaseStatus.IN_PROGRESS.value,
            "resolved":CaseStatus.RESOLVED.value,
            "closed":CaseStatus.RESOLVED.value,
            "complete":CaseStatus.RESOLVED.value,
            "completed":CaseStatus.RESOLVED.value,
            "escalated":CaseStatus.ESCALATED.value,
            "not a complaint":CaseStatus.NOT_A_COMPLAINT.value,

        }
        return mapped.get(text,value)

